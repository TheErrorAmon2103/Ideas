#!/usr/bin/env python
"""Several consecutive beats of the transmural strand, to see whether
beat-to-beat behaviour of isolated cells (e.g. 2:1 repolarisation failure /
EADs in female LQT2 mid cells) survives electrotonic coupling in tissue.
Writes outputs/multibeat/<sex>_<disease>.npz/.json and a figure."""
import argparse
import json
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from chanmap.cellmodel import load_ord
from chanmap.config import OUTPUT_DIR
from chanmap.strand import simulate_strand
from chanmap.tables import CHANNELOPATHIES, SEXES

LAYER_COLORS = {"endo": "#2a78d6", "mid": "#eb6834", "epi": "#1baf7a"}


def per_beat(t, v, layers, cl):
    """For each beat: per-layer mean time above -60 mV and whether every cell
    was back below -80 mV before the next stimulus."""
    rows = []
    for b in range(int(round((t.max() + 20) / cl))):
        sel = (t >= b * cl) & (t < (b + 1) * cl)
        seg = v[sel]
        row = {"beat": b, "all_repolarised": bool((seg[-5:] < -80).all())}
        for layer in ("endo", "mid", "epi"):
            row[f"above_-60_ms_{layer}"] = float((seg[:, layers == layer] > -60).sum(0).mean())
        rows.append(row)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--disease", choices=sorted(CHANNELOPATHIES), default="LQT2")
    p.add_argument("--sexes", nargs="+", choices=SEXES, default=list(SEXES))
    p.add_argument("--beats", type=int, default=4)
    p.add_argument("--prepace", type=int, default=300)
    args = p.parse_args()

    out = OUTPUT_DIR / "multibeat"
    out.mkdir(parents=True, exist_ok=True)
    model = load_ord()
    fig, axes = plt.subplots(2, len(args.sexes), figsize=(6 * len(args.sexes), 5.5), sharex=True, squeeze=False)
    for c, sex in enumerate(args.sexes):
        t0 = time.time()
        r = simulate_strand(model, sex, overrides=CHANNELOPATHIES[args.disease], prepace_beats=args.prepace,
                            tissue_beats=1, record_ms=args.beats * 1000.0)
        t, v, layers = r["t"], r["v"], r["layers"]
        rows = per_beat(t, v, layers, 1000.0)
        np.savez_compressed(out / f"{sex}_{args.disease}.npz", t=t, v=v.astype(np.float32), ecg=r["ecg"],
                            layers=layers)
        (out / f"{sex}_{args.disease}.json").write_text(json.dumps(rows, indent=2))
        print(f"{sex} {args.disease} ({time.time() - t0:.0f} s)")
        for row in rows:
            print("  ", row, flush=True)
        for layer in ("endo", "mid", "epi"):
            idx = np.flatnonzero(layers == layer)[len(np.flatnonzero(layers == layer)) // 2]
            axes[0, c].plot(t, v[:, idx], color=LAYER_COLORS[layer], lw=1.2, label=f"{layer} (cell {idx})")
        e = r["ecg"] - np.median(r["ecg"][t > t.max() - 50])
        axes[1, c].plot(t, e, color="#0b0b0b", lw=1)
        axes[1, c].set_ylim(-0.02, 0.02)
        axes[0, c].set_title(f"{sex}, {args.disease}: {args.beats} beats in tissue", loc="left")
        axes[0, c].legend(frameon=False, fontsize=8)
        axes[1, c].set_xlabel("Time (ms)")
        for ax in axes[:, c]:
            ax.grid(color="#e4e3df")
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
    axes[0, 0].set_ylabel("Vm (mV)")
    axes[1, 0].set_ylabel("Pseudo-ECG (a.u., QRS clipped)")
    fig.tight_layout()
    fig.savefig(out / f"multibeat_{args.disease}.png", dpi=150)
