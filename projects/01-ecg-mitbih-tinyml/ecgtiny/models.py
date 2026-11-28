"""Two small classifiers: a ~2k-parameter 1D CNN and a shallow XGBoost model."""
from __future__ import annotations

import numpy as np
import torch
from torch import nn

from .data import BEAT_LEN, CLASSES


class TinyECGNet(nn.Module):
    """Three conv blocks + global average pool, with RR features concatenated before the head.

    No BatchNorm, so the network maps directly onto CMSIS-NN style int8 kernels.
    """

    def __init__(self, n_rr: int = 5, n_classes: int = len(CLASSES)):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv1d(2, 8, 5, padding=2), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(8, 16, 5, padding=2), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(16, 16, 3, padding=1), nn.ReLU(),
            nn.AdaptiveAvgPool1d(1),
        )
        self.head = nn.Sequential(nn.Linear(16 + n_rr, 16), nn.ReLU(), nn.Linear(16, n_classes))

    def forward(self, beat, rr):
        z = self.features(beat).squeeze(-1)
        return self.head(torch.cat([z, rr], dim=1))


def n_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def xgb_features(beats: np.ndarray, rr: np.ndarray) -> np.ndarray:
    """RR features + a 3x-decimated beat + a few cheap morphology statistics."""
    r = int(0.25 * 128)  # R-peak index in the window
    raw, diff = beats[:, 0], beats[:, 1]
    qrs = raw[:, r - 6: r + 7]
    morph = np.stack([
        raw.max(1), raw.min(1), raw.argmax(1), raw.argmin(1),
        (qrs ** 2).sum(1), np.abs(np.diff(raw, axis=1)).sum(1),
        np.abs(diff).sum(1), (diff ** 2).sum(1),  # distance from the patient's template
    ], axis=1)
    return np.concatenate([rr, raw[:, ::3], diff[:, ::3], morph], axis=1).astype(np.float32)


assert BEAT_LEN == 83
