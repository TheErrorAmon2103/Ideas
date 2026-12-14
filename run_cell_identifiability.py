#!/usr/bin/env python
"""Upper bound on what any ECG could reveal: which conductances are locally
identifiable from the action potentials of all three wall layers, in men and
in women?

Each conductance is scaled by (1 + step) in every layer; the feature vector is
the steady-state AP (Vm, 0-600 ms after the stimulus, every 2 ms) of the
endo, mid and epi cell concatenated. Because an ECG is a lossy projection of
these APs, a conductance that is not identifiable here cannot be identified
from an ECG either (for this model and table).
"""
import argparse
import json
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from chanmap.cellmodel import base_values, load_ord
from chanmap.config import OUTPUT_DIR
from chanmap.identifiability import analyse, sensitivity_matrix
from chanmap.single_cell import steady_state
from chanmap.tables import SEXES, TABLES, layer_factors, table_layers

# 13 parameters. IpCa was added on 5 Dec 2026: the Peirlinck factor that this repo had
# wrongly applied to ICaL belongs to the sarcolemmal Ca pump (see tables.py), so IpCa now
# carries a sex difference of up to 3.17x and cannot be left out of the analysis. ICaL stays
# because it is a major current and the main non-IKr drug target, even though Peirlinck
# apply no sex or layer scaling to it.
PARAMS = ["INaL", "Ito", "ICaL", "IpCa", "IKr", "IKs", "IK1", "INaCa", "INaK", "IKb",
          "Jrel", "Jup", "CMDN"]
SEX_COLORS = {"male": "#2a78d6", "female": "#eb6834"}
GRID = np.arange(0.0, 600.0, 2.0)


def ap_features(model, base, sex, override, args, table, layers):
    parts = []
    for layer in layers:
        f = layer_factors(sex, layer, table=table)
        for k, v in override.items():
            f[k] = f.get(k, 1.0) * v
        _, t, v, _ = steady_state(model, f, cl=args.cl, n_beats=args.prepace, base=base)
        parts.append(np.interp(GRID, t - 20.0, v))     # stimulus at 20 ms
    return np.concatenate(parts)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--step", type=float, default=0.1)
    p.add_argument("--noise-mv", type=float, default=1.0, help="measurement noise SD per sample (mV)")
    p.add_argument("--prepace", type=int, default=300)
    p.add_argument("--cl", type=float, default=1000.0)
    p.add_argument("--table", choices=sorted(TABLES), default="peirlinck",
                   help="sex x layer scaling table (yang_clancy has no mid cell)")
    p.add_argument("--layers", nargs="+", default=None,
                   help="layers to observe; default is every layer the table defines")
    p.add_argument("--tag", default="", help="suffix for the output directory")
    args = p.parse_args()

    table = TABLES[args.table]
    layers = tuple(args.layers) if args.layers else table_layers(table)
    missing = [l for l in layers if l not in table_layers(table)]
    if missing:
        p.error(f"table {args.table!r} does not define layer(s) {missing}")
    print(f"table {args.table}, layers {layers}, {len(PARAMS)} parameters", flush=True)

    out = OUTPUT_DIR / ("cell_identifiability" + (f"_{args.tag}" if args.tag else ""))
    out.mkdir(parents=True, exist_ok=True)
    model = load_ord()
    base = base_values(model)
    results = {}
    for sex in SEXES:
        t0 = time.time()
        y0 = ap_features(model, base, sex, {}, args, table, layers)
        ys = [ap_features(model, base, sex, {n: 1 + args.step}, args, table, layers)
              for n in PARAMS]
        S = sensitivity_matrix(y0, ys, args.step)
        np.save(out / f"S_{sex}.npy", S)
        results[sex] = analyse(S, PARAMS, noise_sd=args.noise_mv)
        print(f"{sex}: {time.time() - t0:.0f} s", flush=True)
    results["_run"] = {"table": args.table, "layers": list(layers), "step": args.step,
                       "noise_mv": args.noise_mv, "prepace": args.prepace, "cl": args.cl}
    (out / "cell_identifiability.json").write_text(json.dumps(results, indent=2))

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    width = 0.38
    for k, sex in enumerate(SEXES):
        sv = np.array(results[sex]["singular_values"])
        axes[0].semilogy(np.arange(1, len(sv) + 1), sv / sv[0], "o-", color=SEX_COLORS[sex], label=sex)
        crlb = [results[sex]["params"][n]["crlb_sd_log"] for n in PARAMS]
        axes[1].bar(np.arange(len(PARAMS)) + (k - 0.5) * width, crlb, width, color=SEX_COLORS[sex], label=sex)
    axes[0].set_title("Singular values of the AP sensitivity matrix (relative)", loc="left", fontsize=10)
    axes[0].set_xlabel("Component")
    axes[1].set_yscale("log")
    axes[1].axhline(np.log(2), color="#52514e", ls="--", lw=1)
    axes[1].text(len(PARAMS) - 0.5, np.log(2) * 1.15, "factor-of-2 uncertainty", ha="right", fontsize=8,
                 color="#52514e")
    axes[1].set_xticks(range(len(PARAMS)), PARAMS, rotation=45)
    axes[1].set_title(f"Cramér-Rao bound on SD of log(conductance), noise {args.noise_mv} mV",
                      loc="left", fontsize=10)
    for ax in axes:
        ax.grid(color="#e4e3df")
        ax.legend(frameon=False)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "cell_identifiability.png", dpi=150)
    for sex in SEXES:
        res = results[sex]
        print(f"\n{sex}: condition number {res['condition_number']:.3g}")
        for n in PARAMS:
            q = res["params"][n]
            print(f"  {n:6s} |S| {q['sensitivity_norm']:8.1f}  CRLB SD(log) joint {q['crlb_sd_log']:.3g}  "
                  f"alone {q['crlb_sd_log_alone']:.3g}")
        print("  most collinear:", [(round(s["gamma"], 1), s["params"]) for s in res["most_collinear_subsets"][:6]])
