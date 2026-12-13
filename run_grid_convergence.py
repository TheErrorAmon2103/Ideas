#!/usr/bin/env python
"""Is the 1D pseudo-ECG T wave converged in space?

README finding 3 calls the 1D T wave fragile on the strength of a grid-spacing
test (0.02 vs 0.01 cm, waveform correlation 0.85). That test was run BEFORE the
5 Dec 2026 I_pCa correction and never redone, so this script redoes it and adds
the third spacing the original lacked.

Two spacings can only show that two answers differ; they cannot show whether
the answer is settling. Three (0.02, 0.01, 0.005 cm) can: if the 0.01-vs-0.005
agreement is much better than 0.02-vs-0.01, the solution is converging and the
reference run at 0.01 cm is near enough. If the two agreements are comparably
poor, the T wave is not converged at any of these spacings and 'fragile' is the
right word.

Reports, per sex, against the finest spacing and between neighbours:
  * Pearson r over the whole recorded trace and over the ST-T window alone
    (the window is what 'T wave' means, and the QRS dominates a full-trace r)
  * T-wave amplitude, T-wave area and QT
  * conduction velocity and transmural dispersion, as a solver sanity check
Control only; disease cases inherit whatever the control case shows.
"""
import argparse
import json
import time

import numpy as np

from chanmap.cellmodel import load_ord
from chanmap.config import OUTPUT_DIR
from chanmap.ecg_features import all_markers
from chanmap.strand import simulate_strand
from chanmap.tables import SEXES


def resample(t, y, grid):
    return np.interp(grid, t, y)


def compare(ta, ya, tb, yb, qrs_end_ms):
    """Pearson r on a common 0.5 ms grid, whole trace and ST-T window."""
    lo = max(ta.min(), tb.min())
    hi = min(ta.max(), tb.max())
    grid = np.arange(lo, hi, 0.5)
    a, b = resample(ta, ya, grid), resample(tb, yb, grid)
    out = {"n_samples": int(grid.size), "r_full": float(np.corrcoef(a, b)[0, 1])}
    w = grid > qrs_end_ms
    if w.sum() > 10:
        aw, bw = a[w], b[w]
        out["r_stt"] = float(np.corrcoef(aw, bw)[0, 1])
        out["stt_from_ms"] = float(qrs_end_ms)
        out["rms_diff_mv"] = float(np.sqrt(np.mean((aw - bw) ** 2)))
        out["rel_rms"] = float(np.sqrt(np.mean((aw - bw) ** 2)) /
                              max(np.sqrt(np.mean(bw ** 2)), 1e-12))
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dxs", nargs="+", type=float, default=[0.02, 0.01, 0.005],
                   help="cell spacings in cm, coarsest first")
    p.add_argument("--sexes", nargs="+", choices=SEXES, default=list(SEXES))
    p.add_argument("--prepace", type=int, default=300)
    p.add_argument("--tissue-beats", type=int, default=1)
    p.add_argument("--record-ms", type=float, default=700.0)
    p.add_argument("--dt", type=float, default=0.001)
    p.add_argument("--threads", type=int, default=None)
    args = p.parse_args()

    out = OUTPUT_DIR / "grid_convergence"
    out.mkdir(parents=True, exist_ok=True)
    model = load_ord()
    report = {"dxs": args.dxs, "dt": args.dt, "prepace": args.prepace,
              "record_ms": args.record_ms, "disease": "control", "sexes": {}}

    for sex in args.sexes:
        runs = {}
        for dx in args.dxs:
            t0 = time.time()
            r = simulate_strand(model, sex, overrides={}, prepace_beats=args.prepace,
                                tissue_beats=args.tissue_beats, dt=args.dt, dx=dx,
                                record_ms=args.record_ms, threads=args.threads)
            if not np.isfinite(r["v"]).all():
                raise RuntimeError(f"non-finite simulation for {sex} dx={dx}")
            m = all_markers(r)
            runs[dx] = {"t": np.asarray(r["t"]), "ecg": np.asarray(r["ecg"]), "m": m,
                        "n_cells": int(r["v"].shape[1])}
            print(f"  {sex} dx={dx} cm, {runs[dx]['n_cells']} cells: QT {m['qt_ms']:.0f} ms, "
                  f"Tamp {m['t_amp']:.5f} mV, Tarea {m['t_area']:.4f}, "
                  f"CV {m['cv_cm_per_s']:.1f} cm/s, TDR {m['tdr_ms']:.1f} ms "
                  f"({time.time() - t0:.0f} s)", flush=True)

        fine = args.dxs[-1]
        entry = {"per_dx": {}, "vs_finest": {}, "neighbours": {}}
        for dx in args.dxs:
            m = runs[dx]["m"]
            entry["per_dx"][str(dx)] = {
                "n_cells": runs[dx]["n_cells"],
                "qt_ms": float(m["qt_ms"]), "t_amp_mv": float(m["t_amp"]),
                "t_area": float(m["t_area"]), "t_peak_ms": float(m["t_peak_ms"]),
                "cv_cm_per_s": float(m["cv_cm_per_s"]), "tdr_ms": float(m["tdr_ms"]),
                "total_activation_ms": float(m["total_activation_ms"]),
            }
        qrs = max(runs[dx]["m"]["total_activation_ms"] for dx in args.dxs)
        for dx in args.dxs[:-1]:
            entry["vs_finest"][f"{dx}_vs_{fine}"] = compare(
                runs[dx]["t"], runs[dx]["ecg"], runs[fine]["t"], runs[fine]["ecg"], qrs)
        for a, b in zip(args.dxs[:-1], args.dxs[1:]):
            entry["neighbours"][f"{a}_vs_{b}"] = compare(
                runs[a]["t"], runs[a]["ecg"], runs[b]["t"], runs[b]["ecg"], qrs)

        report["sexes"][sex] = entry
        for k, v in entry["neighbours"].items():
            print(f"{sex} {k}: r_full {v['r_full']:.4f}, "
                  f"r_ST-T {v.get('r_stt', float('nan')):.4f}, "
                  f"rel RMS {v.get('rel_rms', float('nan')):.3f}", flush=True)
        np.savez_compressed(out / f"ecg_{sex}.npz",
                            **{f"t_{dx}": runs[dx]["t"] for dx in args.dxs},
                            **{f"ecg_{dx}": runs[dx]["ecg"] for dx in args.dxs})

    (out / "grid_convergence.json").write_text(json.dumps(report, indent=2))
    print(f"\nwritten {out / 'grid_convergence.json'}")
