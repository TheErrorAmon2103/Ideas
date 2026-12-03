#!/usr/bin/env python
"""Transmural strand pseudo-ECGs for men and women, with and without a
channelopathy. Writes outputs/strand/<sex>_<disease>.npz, markers.json and a figure."""
import argparse
import json
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from chanmap.cellmodel import load_ord
from chanmap.config import OUTPUT_DIR
from chanmap.ecg_features import all_markers
from chanmap.strand import simulate_strand
from chanmap.tables import CHANNELOPATHIES, SEXES

SEX_COLORS = {"male": "#2a78d6", "female": "#eb6834"}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--diseases", nargs="+", choices=sorted(CHANNELOPATHIES), default=["control", "LQT1", "LQT2", "LQT3"])
    p.add_argument("--sexes", nargs="+", choices=SEXES, default=list(SEXES))
    p.add_argument("--prepace", type=int, default=300)
    p.add_argument("--tissue-beats", type=int, default=1)
    p.add_argument("--record-ms", type=float, default=700.0)
    p.add_argument("--dt", type=float, default=0.001)
    p.add_argument("--threads", type=int, default=None)
    args = p.parse_args()

    out = OUTPUT_DIR / "strand"
    out.mkdir(parents=True, exist_ok=True)
    model = load_ord()
    markers_path = out / "markers.json"
    markers = json.loads(markers_path.read_text()) if markers_path.exists() else {}
    for disease in args.diseases:
        for sex in args.sexes:
            t0 = time.time()
            r = simulate_strand(model, sex, overrides=CHANNELOPATHIES[disease], prepace_beats=args.prepace,
                                tissue_beats=args.tissue_beats, dt=args.dt, threads=args.threads,
                                record_ms=args.record_ms)
            if not np.isfinite(r["v"]).all():
                print(f"{sex} {disease}: non-finite values, skipped")
                continue
            m = all_markers(r)
            markers[f"{sex}_{disease}"] = m
            np.savez_compressed(out / f"{sex}_{disease}.npz", t=r["t"], x=r["x"], v=r["v"].astype(np.float32),
                                ecg=r["ecg"], layers=r["layers"])
            markers_path.write_text(json.dumps(markers, indent=2))
            print(f"{sex:6s} {disease:7s} QT(tissue) {m['qt_tissue_ms']:.0f} ms  QT(ECG) {m['qt_ms']:.0f}  "
                  f"Tpeak {m['t_peak_ms']:.0f}  T area {m['t_area']:.4f}  "
                  f"Tamp {m['t_amp']:.4f}  TDR {m['tdr_ms']:.0f}  CV {m['cv_cm_per_s']:.1f} cm/s  "
                  f"APD90 endo/mid/epi {m['apd90_endo_ms']:.0f}/{m['apd90_mid_ms']:.0f}/{m['apd90_epi_ms']:.0f}  "
                  f"({time.time() - t0:.0f} s)", flush=True)

    # Figure: pseudo-ECG per disease, men vs women.
    diseases = [d for d in args.diseases if any((out / f"{s}_{d}.npz").exists() for s in SEXES)]
    fig, axes = plt.subplots(1, len(diseases), figsize=(3.6 * len(diseases), 3.4), sharey=True, squeeze=False)
    for ax, d in zip(axes[0], diseases):
        for s in SEXES:
            f = out / f"{s}_{d}.npz"
            if not f.exists():
                continue
            z = np.load(f)
            ecg = z["ecg"] - np.median(z["ecg"][z["t"] > z["t"].max() - 50])
            m = markers[f"{s}_{d}"]
            ax.plot(z["t"], ecg, color=SEX_COLORS[s], lw=1.6, label=f"{s} (QT {m['qt_tissue_ms']:.0f} ms)")
        ax.set_title(d, loc="left")
        ax.set_xlim(0, 600)
        ax.set_ylim(-0.004, 0.006)
        ax.set_xlabel("Time (ms)")
        ax.grid(color="#e4e3df")
        ax.legend(frameon=False, fontsize=8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0][0].set_ylabel("Pseudo-ECG (a.u.)")
    fig.suptitle("Transmural strand pseudo-ECG (QRS clipped), O'Hara-Rudy with Peirlinck 2021 sex x layer scaling",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "pseudo_ecg_sex_disease.png", dpi=150)
