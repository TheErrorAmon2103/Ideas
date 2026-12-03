"""Poincaré (return-map) analysis of RR intervals: SD1/SD2 metrics and plot images."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse

from .config import AAMI_CLASSES, AAMI_NAMES

# Fixed colour per class (colour follows the class, not its frequency), with a
# distinct marker for each so classes stay separable without colour vision.
CLASS_STYLE = {
    "N": ("#2a78d6", "o"),
    "V": ("#eb6834", "s"),
    "S": ("#1baf7a", "^"),
    "F": ("#6250d6", "D"),
    "Q": ("#52514e", "x"),
    None: ("#9a9893", "."),   # beats without a reference label
}
INK = "#0b0b0b"
INK_MUTED = "#52514e"
GRID = "#e4e3df"


def poincare_metrics(rr_s):
    """Standard Poincaré / time-domain HRV metrics from RR intervals in seconds."""
    rr_ms = np.asarray(rr_s, dtype=float) * 1000.0
    if len(rr_ms) < 3:
        return {}
    x, y = rr_ms[:-1], rr_ms[1:]
    sd1 = np.std((y - x) / np.sqrt(2), ddof=1)
    sd2 = np.std((y + x) / np.sqrt(2), ddof=1)
    return {
        "n_intervals": int(len(rr_ms)),
        "mean_rr_ms": float(rr_ms.mean()),
        "mean_hr_bpm": float(60000.0 / rr_ms.mean()),
        "sdnn_ms": float(np.std(rr_ms, ddof=1)),
        "rmssd_ms": float(np.sqrt(np.mean(np.diff(rr_ms) ** 2))),
        "sd1_ms": float(sd1),
        "sd2_ms": float(sd2),
        "sd1_sd2_ratio": float(sd1 / sd2) if sd2 > 0 else float("nan"),
    }


def plot_poincare(rr_s, out_path, labels=None, title="Poincaré plot", dpi=150):
    """Scatter RR[n] against RR[n+1] and save a PNG.

    ``labels`` (optional) gives one AAMI class per RR interval: the class of the
    beat that ends it. Point (RR[n], RR[n+1]) is coloured by the beat shared by
    both intervals, so a premature beat (short RR before, long RR after) shows
    up as an off-diagonal cluster.
    """
    rr_ms = np.asarray(rr_s, dtype=float) * 1000.0
    x, y = rr_ms[:-1], rr_ms[1:]
    m = poincare_metrics(rr_s)

    fig, ax = plt.subplots(figsize=(6, 6))
    if labels is None:
        color, marker = CLASS_STYLE["N"]
        ax.scatter(x, y, s=10, c=color, marker=marker, alpha=0.5, linewidths=0)
    else:
        point_labels = np.asarray(labels, dtype=object)[:-1]
        for cls in AAMI_CLASSES + [None]:
            sel = point_labels == cls if cls is not None else np.array(
                [lab is None for lab in point_labels], dtype=bool)
            if not sel.any():
                continue
            color, marker = CLASS_STYLE[cls]
            name = f"{cls} - {AAMI_NAMES[cls]}" if cls else "Unlabelled"
            ax.scatter(x[sel], y[sel], s=14 if cls != "N" else 10, c=color, marker=marker,
                       alpha=0.55 if cls == "N" else 0.85,
                       linewidths=0 if marker != "x" else 1,
                       label=f"{name} (n={sel.sum()})")
        ax.legend(loc="best", fontsize=8, frameon=True, framealpha=0.9, edgecolor="none", labelcolor=INK)

    lo = min(x.min(), y.min()) * 0.9
    hi = max(x.max(), y.max()) * 1.05
    ax.plot([lo, hi], [lo, hi], color=INK_MUTED, lw=1, ls="--", zorder=0)

    if m:
        center = (x.mean(), y.mean())
        ax.add_patch(Ellipse(center, width=2 * m["sd2_ms"], height=2 * m["sd1_ms"], angle=45,
                             fill=False, edgecolor=INK, lw=1.5))
        ax.text(0.98, 0.02,
                f"SD1 = {m['sd1_ms']:.1f} ms\nSD2 = {m['sd2_ms']:.1f} ms\n"
                f"SD1/SD2 = {m['sd1_sd2_ratio']:.2f}\nmean HR = {m['mean_hr_bpm']:.0f} bpm",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=9, color=INK)

    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal")
    ax.set_xlabel("RR$_n$ (ms)", color=INK)
    ax.set_ylabel("RR$_{n+1}$ (ms)", color=INK)
    ax.set_title(title, color=INK, loc="left")
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi)
    plt.close(fig)
    return m


def plot_windowed_poincare(rr_s, rr_end_times, out_dir, labels=None, window_s=300.0,
                           min_intervals=20, prefix="window"):
    """Write one Poincaré image per ``window_s``-second segment (default 5 min,
    the conventional short-term HRV window). Returns per-window metrics."""
    rr_s = np.asarray(rr_s)
    rr_end_times = np.asarray(rr_end_times)
    labels = None if labels is None else np.asarray(labels, dtype=object)
    results = []
    n_windows = int(np.ceil(rr_end_times.max() / window_s)) if len(rr_end_times) else 0
    for w in range(n_windows):
        sel = (rr_end_times >= w * window_s) & (rr_end_times < (w + 1) * window_s)
        if sel.sum() < min_intervals:
            continue
        t0, t1 = w * window_s, (w + 1) * window_s
        m = plot_poincare(rr_s[sel], Path(out_dir) / f"{prefix}_{w:03d}.png",
                          labels=None if labels is None else labels[sel],
                          title=f"Poincaré plot  {t0 / 60:.0f}-{t1 / 60:.0f} min")
        results.append({"window": w, "start_s": t0, "end_s": t1, **m})
    return results
