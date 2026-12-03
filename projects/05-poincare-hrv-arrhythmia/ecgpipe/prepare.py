"""Per-record processing (clean -> R-peaks -> RR -> Poincaré plots -> beats) and
dataset assembly."""
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from .beats import RR_FEATURE_NAMES, beat_labels, extract_beats
from .config import AAMI_CLASSES, DATA_DIR, OUTPUT_DIR
from .download import load_record
from .model import PoincareRasterizer
from .poincare import CLASS_STYLE, INK, INK_MUTED, GRID, plot_poincare, plot_windowed_poincare, poincare_metrics
from .preprocess import clean_ecg
from .rpeaks import detect_rpeaks, evaluate_detection, rr_intervals


def plot_cleaning(raw, clean, fs, rpeaks, labels, out_path, seconds=10.0, lead="MLII"):
    """Raw vs cleaned signal for the first ``seconds`` with detected peaks marked by class."""
    n = int(seconds * fs)
    t = np.arange(n) / fs
    fig, axes = plt.subplots(2, 1, figsize=(11, 5), sharex=True)
    axes[0].plot(t, raw[:n], color=INK_MUTED, lw=0.8)
    axes[0].set_title(f"Raw {lead}", color=INK, loc="left", fontsize=10)
    axes[1].plot(t, clean[:n], color=CLASS_STYLE["N"][0], lw=0.9)
    axes[1].set_title("Cleaned (baseline removed, notch, 0.5–40 Hz band-pass) with detected R-peaks",
                      color=INK, loc="left", fontsize=10)
    shown = set()
    for p, lab in zip(rpeaks, labels):
        if p >= n:
            break
        color, marker = CLASS_STYLE[lab]
        name = lab or "Unlabelled"
        axes[1].scatter(p / fs, clean[p], color=color, marker=marker, s=30, zorder=3,
                        label=None if name in shown else name)
        shown.add(name)
    axes[1].legend(loc="upper right", fontsize=8, frameon=False)
    for ax in axes:
        ax.grid(color=GRID, lw=0.6)
        ax.set_ylabel("mV", color=INK_MUTED)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[1].set_xlabel("Time (s)", color=INK_MUTED)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def process_record(record, data_dir=DATA_DIR, out_dir=OUTPUT_DIR, channel=0, detector="pantompkins",
                   notch_hz=60.0, window_s=300.0, beat_len=256, n_context=32):
    """Run the signal pipeline on one record and write its plots and tables.

    Writes to ``out_dir/records/<record>/``: rr_intervals.csv, poincare.png,
    poincare_windows/*.png, cleaning.png, summary.json and clean.npz.
    Returns (X, T, rr_features, ctx, y, peaks, summary).
    """
    rec_dir = Path(out_dir) / "records" / str(record)
    rec_dir.mkdir(parents=True, exist_ok=True)

    raw, fs, ann, lead = load_record(str(record), data_dir, channel)
    clean = clean_ecg(raw, fs, notch_hz=notch_hz)
    peaks = detect_rpeaks(clean, fs, method=detector)
    labels = beat_labels(peaks, ann, fs)
    detection = evaluate_detection(peaks, ann, fs)

    rr, valid = rr_intervals(peaks, fs)
    rr_labels = np.array(labels[1:], dtype=object)       # class of the beat that ends each interval
    rr_end_t = peaks[1:] / fs
    with open(rec_dir / "rr_intervals.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["beat_index", "r_peak_sample", "time_s", "rr_s", "valid", "label"])
        for i, (r, ok) in enumerate(zip(rr, valid)):
            w.writerow([i + 1, int(peaks[i + 1]), f"{rr_end_t[i]:.4f}", f"{r:.4f}", int(ok),
                        rr_labels[i] or ""])

    rr_v, lab_v, t_v = rr[valid], rr_labels[valid], rr_end_t[valid]
    hrv = plot_poincare(rr_v, rec_dir / "poincare.png", labels=lab_v,
                        title=f"Record {record}: Poincaré plot (whole record)")
    windows = plot_windowed_poincare(rr_v, t_v, rec_dir / "poincare_windows", labels=lab_v,
                                     window_s=window_s)
    plot_cleaning(raw, clean, fs, peaks, labels, rec_dir / "cleaning.png", lead=lead)
    np.savez_compressed(rec_dir / "clean.npz", clean=clean.astype(np.float32), fs=fs, rpeaks=peaks)

    X, T, feats, ctx, y, beat_peaks = extract_beats(clean, fs, peaks, labels, length=beat_len,
                                                    n_context=n_context)
    counts = {c: int((y == i).sum()) for i, c in enumerate(AAMI_CLASSES)}
    summary = {
        "record": str(record), "lead": lead, "fs": fs, "duration_s": len(raw) / fs,
        "detector": detector, "detection": detection,
        "rr": {"n": int(len(rr)), "n_valid": int(valid.sum())},
        "hrv_whole_record": hrv, "hrv_windows": windows, "beats": counts,
    }
    (rec_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    print(f"  {record}: {detection['detected_beats']} peaks "
          f"(Se {detection['sensitivity']:.3f}, +P {detection['ppv']:.3f}), "
          f"{len(y)} labelled beats {counts}")
    return X, T, feats, ctx, y, beat_peaks, summary


def plot_beat_poincare_examples(X, ctx, y, out_path, per_class=4, seed=0):
    """Show, for a few beats per class, the waveform and the 2-channel Poincaré
    image the model receives (context cloud in grey, the beat's own point in colour)."""
    rng = np.random.default_rng(seed)
    classes = [c for c in range(len(AAMI_CLASSES)) if (y == c).any()]
    raster = PoincareRasterizer()
    fig, axes = plt.subplots(len(classes), 2 * per_class, figsize=(2.0 * 2 * per_class, 2.1 * len(classes)),
                             squeeze=False)
    for row, c in enumerate(classes):
        idx = rng.choice(np.flatnonzero(y == c), size=min(per_class, (y == c).sum()), replace=False)
        with torch.no_grad():
            imgs = raster(torch.from_numpy(ctx[idx])).numpy()
        color = CLASS_STYLE[AAMI_CLASSES[c]][0]
        for k in range(per_class):
            ax_w, ax_p = axes[row, 2 * k], axes[row, 2 * k + 1]
            for ax in (ax_w, ax_p):
                ax.set_xticks([])
                ax.set_yticks([])
            if k >= len(idx):
                ax_w.axis("off")
                ax_p.axis("off")
                continue
            ax_w.plot(X[idx[k], 0], color=color, lw=1)
            rgb = np.ones(imgs.shape[-2:] + (3,))
            rgb -= 0.55 * imgs[k, 0][..., None]
            cur = imgs[k, 1][..., None]
            rgb = rgb * (1 - cur) + cur * np.array(matplotlib.colors.to_rgb(color))
            ax_p.imshow(np.clip(rgb, 0, 1), origin="lower")
            if k == 0:
                ax_w.set_ylabel(AAMI_CLASSES[c], color=INK, rotation=0, labelpad=12, fontsize=12)
        if row == 0:
            for k in range(per_class):
                axes[0, 2 * k].set_title("beat", fontsize=8, color=INK_MUTED)
                axes[0, 2 * k + 1].set_title("Poincaré image", fontsize=8, color=INK_MUTED)
    fig.suptitle("Model inputs per class: beat waveform and local Poincaré image "
                 "(x = RR$_n$, y = RR$_{n+1}$, 0.3–2.0 × median RR)", color=INK, fontsize=10)
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)


def build_dataset(records, out_path, n_context=32, **kwargs):
    """Process every record and save one beats dataset (.npz)."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    parts = {k: [] for k in ("X", "template", "rr", "ctx", "y", "record", "r_peak")}
    summaries = []
    for rec in records:
        X, T, feats, ctx, y, peaks, summary = process_record(rec, n_context=n_context, **kwargs)
        for k, v in zip(parts, (X, T, feats, ctx, y, np.full(len(y), str(rec)), peaks)):
            parts[k].append(v)
        summaries.append(summary)
    data = {k: np.concatenate(v) for k, v in parts.items()}
    np.savez_compressed(out_path, **data, classes=np.array(AAMI_CLASSES),
                        rr_features=np.array(RR_FEATURE_NAMES))

    det = [s["detection"] for s in summaries]
    tp, fp, fn = (sum(d[k] for d in det) for k in ("tp", "fp", "fn"))
    counts = {c: int((data["y"] == i).sum()) for i, c in enumerate(AAMI_CLASSES)}
    overview = {"records": [str(r) for r in records], "n_beats": int(len(data["y"])), "beats": counts,
                "detection": {"tp": tp, "fp": fp, "fn": fn,
                              "sensitivity": tp / max(tp + fn, 1), "ppv": tp / max(tp + fp, 1)}}
    (out_path.parent / "dataset_summary.json").write_text(json.dumps(overview, indent=2))
    plot_beat_poincare_examples(data["X"], data["ctx"], data["y"],
                                out_path.parent / "beat_poincare_examples.png")
    print(f"Saved {len(data['y'])} beats {counts} to {out_path}")
    print(f"R-peak detection over {len(records)} records: Se {overview['detection']['sensitivity']:.4f}, "
          f"+P {overview['detection']['ppv']:.4f}")
    return out_path
