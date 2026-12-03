"""Beat classifiers: a 1D ResNet on the waveform, a 2D CNN on a per-beat Poincaré
image, and a fusion of the two.

All models take the same inputs, ``forward(x, rr, ctx)``:
    x   (B, C, L)   z-scored beat waveform (channel 0) and, optionally, the
                    patient's local median beat (channel 1)
    rr  (B, F)      RR timing features (F may be 0)
    ctx (B, K + 1)  normalised RR sequence ending one interval after the beat
                    (see ``ecgpipe.beats.rr_context``); NaN = missing
"""
import math

import torch
from torch import nn

MODEL_KINDS = ("resnet1d", "poincare", "fusion")


class BasicBlock1d(nn.Module):
    """Two 1D convolutions with batch norm and an identity (or 1x1 projection) shortcut."""

    def __init__(self, in_ch, out_ch, stride=1, kernel_size=7, dropout=0.1):
        super().__init__()
        pad = kernel_size // 2
        self.conv1 = nn.Conv1d(in_ch, out_ch, kernel_size, stride=stride, padding=pad, bias=False)
        self.bn1 = nn.BatchNorm1d(out_ch)
        self.conv2 = nn.Conv1d(out_ch, out_ch, kernel_size, padding=pad, bias=False)
        self.bn2 = nn.BatchNorm1d(out_ch)
        self.relu = nn.ReLU(inplace=True)
        self.dropout = nn.Dropout(dropout)
        self.shortcut = nn.Identity()
        if stride != 1 or in_ch != out_ch:
            self.shortcut = nn.Sequential(
                nn.Conv1d(in_ch, out_ch, 1, stride=stride, bias=False), nn.BatchNorm1d(out_ch))

    def forward(self, x):
        out = self.dropout(self.relu(self.bn1(self.conv1(x))))
        out = self.bn2(self.conv2(out))
        return self.relu(out + self.shortcut(x))


class ResNet1DEncoder(nn.Module):
    """Stem -> residual stages (channels double, length halves) -> global average pool."""

    def __init__(self, in_channels=1, base_filters=32, blocks_per_stage=(2, 2, 2)):
        super().__init__()
        self.stem = nn.Sequential(
            nn.Conv1d(in_channels, base_filters, 15, stride=2, padding=7, bias=False),
            nn.BatchNorm1d(base_filters),
            nn.ReLU(inplace=True),
            nn.MaxPool1d(3, stride=2, padding=1),
        )
        layers, ch = [], base_filters
        for i, n_blocks in enumerate(blocks_per_stage):
            out_ch = base_filters * 2 ** i
            for j in range(n_blocks):
                layers.append(BasicBlock1d(ch, out_ch, stride=2 if (i > 0 and j == 0) else 1))
                ch = out_ch
        self.stages = nn.Sequential(*layers)
        self.pool = nn.AdaptiveAvgPool1d(1)
        self.out_dim = ch

    def forward(self, x):
        return self.pool(self.stages(self.stem(x))).flatten(1)


def _valid_pairs(ctx):
    """Consecutive (RR[n], RR[n+1]) pairs of each context and a mask of complete pairs."""
    x, y = ctx[:, :-1], ctx[:, 1:]
    valid = torch.isfinite(x) & torch.isfinite(y)
    return torch.where(valid, x, 0.0), torch.where(valid, y, 0.0), valid.float()


def poincare_descriptors(ctx):
    """SD1, SD2 and SD1/SD2 of each beat's local Poincaré plot (in median-RR units)."""
    x, y, w = _valid_pairs(ctx)
    n = w.sum(1).clamp_min(1.0)
    d1 = (y - x) / math.sqrt(2)          # spread across the identity line
    d2 = (y + x) / math.sqrt(2)          # spread along it

    def masked_std(d):
        mean = (d * w).sum(1) / n
        return torch.sqrt((((d - mean[:, None]) ** 2) * w).sum(1) / n + 1e-8)

    sd1, sd2 = masked_std(d1), masked_std(d2)
    return torch.stack([sd1, sd2, sd1 / (sd2 + 1e-3)], dim=1)


class PoincareRasterizer(nn.Module):
    """Draw a beat's local Poincaré plot as a 2-channel image.

    Channel 0: every (RR[n], RR[n+1]) point in the context, each a Gaussian blob,
               scaled to a peak of 1 - the patient's recent rhythm.
    Channel 1: only the beat's own (pre-RR, post-RR) point - where this beat
               falls relative to that rhythm.
    Axes run from ``lo`` to ``hi`` times the record's median RR; rows are RR[n+1]
    (bottom = short) and columns RR[n]. Rendering runs on the model's device, so
    images never need to be stored on disk.
    """

    def __init__(self, size=48, lo=0.3, hi=2.0, sigma=0.04):
        super().__init__()
        self.size, self.lo, self.hi, self.sigma = size, lo, hi, sigma
        self.register_buffer("grid", torch.linspace(lo, hi, size), persistent=False)

    def forward(self, ctx):
        x, y, w = _valid_pairs(ctx)
        x, y = x.clamp(self.lo, self.hi), y.clamp(self.lo, self.hi)
        gx = torch.exp(-(self.grid - x[..., None]) ** 2 / (2 * self.sigma ** 2))   # (B, P, S)
        gy = torch.exp(-(self.grid - y[..., None]) ** 2 / (2 * self.sigma ** 2))
        density = torch.einsum("bp,bpi,bpj->bij", w, gy, gx)
        density = density / density.amax(dim=(1, 2), keepdim=True).clamp_min(1e-6)
        current = gy[:, -1, :, None] * gx[:, -1, None, :] * w[:, -1, None, None]
        return torch.stack([density, current], dim=1)


class PoincareEncoder(nn.Module):
    """Small 2D CNN on the rasterised Poincaré image, plus the SD1/SD2 descriptors."""

    def __init__(self, image_size=48, channels=(16, 32, 64)):
        super().__init__()
        self.rasterizer = PoincareRasterizer(size=image_size)
        layers, in_ch = [], 2
        for ch in channels:
            layers += [nn.Conv2d(in_ch, ch, 3, padding=1, bias=False), nn.BatchNorm2d(ch),
                       nn.ReLU(inplace=True), nn.MaxPool2d(2)]
            in_ch = ch
        self.cnn = nn.Sequential(*layers, nn.AdaptiveAvgPool2d(1), nn.Flatten())
        self.out_dim = in_ch + 3

    def forward(self, ctx):
        return torch.cat([self.cnn(self.rasterizer(ctx)), poincare_descriptors(ctx)], dim=1)


class ArrhythmiaNet(nn.Module):
    """Late fusion: [waveform features | Poincaré features | RR features] -> MLP head.

    ``kind`` picks the branches: "resnet1d" (waveform only), "poincare"
    (Poincaré image only) or "fusion" (both).
    """

    def __init__(self, n_classes, kind="fusion", n_rr_features=4, in_channels=1, dropout=0.3):
        super().__init__()
        if kind not in MODEL_KINDS:
            raise ValueError(f"Unknown model kind {kind!r}; choose from {MODEL_KINDS}")
        self.kind = kind
        self.wave = ResNet1DEncoder(in_channels) if kind in ("resnet1d", "fusion") else None
        self.poincare = PoincareEncoder() if kind in ("poincare", "fusion") else None
        self.n_rr_features = n_rr_features
        dim = n_rr_features + sum(b.out_dim for b in (self.wave, self.poincare) if b is not None)
        self.head = nn.Sequential(
            nn.Linear(dim, 64),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
            nn.Linear(64, n_classes),
        )

    def forward(self, x, rr, ctx):
        parts = []
        if self.wave is not None:
            parts.append(self.wave(x))
        if self.poincare is not None:
            parts.append(self.poincare(ctx))
        if self.n_rr_features:
            parts.append(rr)
        return self.head(torch.cat(parts, dim=1))
