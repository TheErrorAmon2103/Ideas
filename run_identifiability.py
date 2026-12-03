#!/usr/bin/env python
"""Which conductances can the (pseudo-)ECG identify, in men and in women?

For each sex: one baseline strand simulation plus one per conductance scaled by
(1 + step) in every layer. Builds the sensitivity matrix of the ST-T waveform
and analyses it (see chanmap.identifiability). Raw runs are cached in
outputs/identifiability/runs/ so the analysis can be redone without simulating.
"""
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
from chanmap.identifiability import analyse, ecg_feature_vector, sensitivity_matrix
from chanmap.strand import simulate_strand
from chanmap.tables import SEXES

PARAMS = ["INaL", "Ito", "ICaL", "IKr", "IKs", "IK1", "INaCa", "INaK", "IKb", "Jrel", "Jup", "CMDN"]
SEX_COLORS = {"male": "#2a78d6", "female": "#eb6834"}


def run_cached(model, sex, overrides, path, args):
    if path.exists():
        z = np.load(path, allow_pickle=False)
        return {k: z[k] for k in z.files}
    t0 = time.time()
    r = simulate_strand(model, sex, overrides=overrides, prepace_beats=args.prepace,
                        tissue_beats=args.tissue_beats, dt=args.dt)
    if not np.isfinite(r["v"]).all():
        raise RuntimeError(f"non-finite simulation for {sex} {overrides}")
    m = all_markers(r)
    np.savez_compressed(path, t=r["t"], ecg=r["ecg"], qrs_end=np.nanmax(m["total_activation_ms"]),
                        markers=json.dumps(m))
    print(f"  {sex} {overrides or 'baseline'}: QT {m['qt_ms']:.0f} ms, Tamp {m['t_amp']:.4f} "
          f"({time.time() - t0:.0f} s)", flush=True)
    return {"t": r["t"], "ecg": r["ecg"], "qrs_end": m["total_activation_ms"], "markers": json.dumps(m)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sexes", nargs="+", choices=SEXES, default=list(SEXES))
    p.add_argument("--step", type=float, default=0.1, help="relative conductance perturbation")
    p.add_argument("--noise", type=float, default=0.05,
                   help="ECG noise SD as a fraction of the baseline T-wave amplitude (for the CRLB)")
    p.add_argument("--prepace", type=int, default=200)
    p.add_argument("--tissue-beats", type=int, default=1)
    p.add_argument("--dt", type=float, default=0.001)
    args = p.parse_args()

    out = OUTPUT_DIR / "identifiability"
    (out / "runs").mkdir(parents=True, exist_ok=True)
    model = load_ord()
    results = {}
    for sex in args.sexes:
        print(f"== {sex}", flush=True)
        base = run_cached(model, sex, {}, out / "runs" / f"{sex}_base.npz", args)
        grid, y0 = ecg_feature_vector(base["t"], base["ecg"], qrs_end=60.0)
        ys = []
        for name in PARAMS:
            r = run_cached(model, sex, {name: 1 + args.step}, out / "runs" / f"{sex}_{name}.npz", args)
            ys.append(ecg_feature_vector(r["t"], r["ecg"], qrs_end=60.0)[1])
        S = sensitivity_matrix(y0, ys, args.step)
        t_amp = abs(json.loads(str(base["markers"]))["t_amp"])
        res = analyse(S, PARAMS, noise_sd=args.noise * t_amp)
        res["baseline_markers"] = json.loads(str(base["markers"]))
        res["noise_sd"] = args.noise * t_amp
        results[sex] = res
        np.save(out / f"S_{sex}.npy", S)
    (out / "identifiability.json").write_text(json.dumps(results, indent=2))

    # Figures: singular value spectra and per-parameter CRLB, men vs women.
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    width = 0.38
    for k, sex in enumerate(results):
        sv = np.array(results[sex]["singular_values"])
        axes[0].semilogy(np.arange(1, len(sv) + 1), sv / sv[0], "o-", color=SEX_COLORS[sex], label=sex)
        crlb = [results[sex]["params"][n]["crlb_sd_log"] for n in PARAMS]
        axes[1].bar(np.arange(len(PARAMS)) + (k - 0.5) * width, crlb, width, color=SEX_COLORS[sex], label=sex)
    axes[0].set_title("Singular values of the ST-T sensitivity matrix (relative)", loc="left", fontsize=10)
    axes[0].set_xlabel("Component")
    axes[1].set_yscale("log")
    axes[1].axhline(np.log(2), color="#52514e", ls="--", lw=1)
    axes[1].text(len(PARAMS) - 0.5, np.log(2) * 1.15, "factor-of-2 uncertainty", ha="right", fontsize=8, color="#52514e")
    axes[1].set_xticks(range(len(PARAMS)), PARAMS, rotation=45)
    axes[1].set_title(f"Cramér-Rao bound on SD of log(conductance), noise {args.noise:.0%} of T amplitude",
                      loc="left", fontsize=10)
    for ax in axes:
        ax.grid(color="#e4e3df")
        ax.legend(frameon=False)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "identifiability.png", dpi=150)
    for sex, res in results.items():
        print(f"\n{sex}: condition number {res['condition_number']:.3g}")
        for n in PARAMS:
            q = res["params"][n]
            print(f"  {n:6s} |S| {q['sensitivity_norm']:.3g}  CRLB SD(log) {q['crlb_sd_log']:.3g} "
                  f"(alone {q['crlb_sd_log_alone']:.3g})")
        print("  most collinear:", [(round(s['gamma'], 1), s['params']) for s in res["most_collinear_subsets"][:5]])
