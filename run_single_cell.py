#!/usr/bin/env python
"""Steady-state action potentials for every sex x layer combination (and,
optionally, channelopathy), with APD biomarkers. Writes outputs/single_cell/."""
import argparse
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from chanmap.cellmodel import base_values, load_ord
from chanmap.config import OUTPUT_DIR
from chanmap.single_cell import steady_state
from chanmap.tables import CHANNELOPATHIES, LAYERS, SEXES, layer_factors

LAYER_COLORS = {"endo": "#2a78d6", "mid": "#eb6834", "epi": "#1baf7a"}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cl", type=float, default=1000.0, help="pacing cycle length (ms)")
    p.add_argument("--beats", type=int, default=500, help="pre-pacing beats")
    p.add_argument("--disease", choices=sorted(CHANNELOPATHIES), default="control")
    args = p.parse_args()

    out = OUTPUT_DIR / "single_cell"
    out.mkdir(parents=True, exist_ok=True)
    model = load_ord()
    base = base_values(model)
    results = {}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, sex in zip(axes, SEXES):
        for layer in LAYERS:
            f = layer_factors(sex, layer)
            for k, v in CHANNELOPATHIES[args.disease].items():
                f[k] = f.get(k, 1.0) * v
            _, t, v, m = steady_state(model, f, cl=args.cl, n_beats=args.beats, base=base)
            results[f"{sex}_{layer}"] = m
            print(f"{sex:6s} {layer:4s} APD90 {m['apd90_ms']:6.1f} ms  APD50 {m['apd50_ms']:6.1f} ms  "
                  f"Vrest {m['v_rest_mV']:6.1f} mV  peak Cai {m['cai_peak_uM']:.2f} uM")
            ax.plot(t, v, color=LAYER_COLORS[layer], lw=1.8, label=f"{layer} (APD90 {m['apd90_ms']:.0f} ms)")
        ax.set_title(f"{sex.capitalize()} ({args.disease})", loc="left")
        ax.set_xlim(0, 600)
        ax.set_xlabel("Time (ms)")
        ax.grid(color="#e4e3df")
        ax.legend(frameon=False, fontsize=8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("Vm (mV)")
    fig.suptitle(f"Sex-specific O'Hara-Rudy action potentials, CL {args.cl:.0f} ms "
                 "(Peirlinck 2021 sex x layer scaling)", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / f"action_potentials_{args.disease}.png", dpi=150)
    (out / f"apd_{args.disease}.json").write_text(json.dumps(
        {"cl_ms": args.cl, "beats": args.beats, "disease": args.disease, "results": results}, indent=2))
