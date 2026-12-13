#!/usr/bin/env python
"""Why does the I_Ks / late-I_Na collinearity collapse between 120 and 150 bpm?

docs/separability.md records the observation and offers a hypothesis: I_Ks
deactivates slowly, so once the diastolic interval falls below its deactivation
time constant the xs1 gate no longer returns to rest between beats and I_Ks
starts the next AP already partly activated. That was never tested. This script
tests it.

Two measurements per cycle length, per sex, per layer:

  1. GATING. xs1 and xs2 immediately before the next stimulus (end-diastolic
     residual activation), their peak within the beat, and the integrated I_Ks
     charge. If the hypothesis holds, end-diastolic xs1 should be flat across
     slow rates and rise sharply where gamma collapses.

  2. SENSITIVITY TIME COURSE. dV/dlog(g) against time for I_Ks and for late
     I_Na in the mid cell. This is what the collinearity index actually sees:
     two currents are confounded when these two curves are the same shape up to
     a sign. Accumulation only explains the rotation if it changes the SHAPE of
     the I_Ks curve, not merely its size, so the shapes are compared directly
     via their correlation - which is the cosine the angle in the figure is
     computed from.

350 ms is excluded: the male mid cell alternates by 12.1 ms there.
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import myokit
import numpy as np

from chanmap.cellmodel import apply_factors, base_values, load_ord, qnames
from chanmap.config import OUTPUT_DIR
from chanmap.single_cell import protocol
from chanmap.tables import LAYERS, SEXES, layer_factors

STIM_AT = 20.0
SEX_COLORS = {"male": "#2a78d6", "female": "#eb6834"}
GRID = "#e4e3df"
INK = "#52514e"


def run(model, base, sex, layer, cl, prepace, override=None):
    """One steady-state beat, logging V, the I_Ks gates and I_Ks itself."""
    f = layer_factors(sex, layer)
    for k, v in (override or {}).items():
        f[k] = f.get(k, 1.0) * v
    m = apply_factors(model.clone(), f, base)
    sim = myokit.Simulation(m, protocol(cl))
    sim.pre(prepace * cl)
    tq, vq, _ = qnames(m)
    log = sim.run(cl, log=[tq, vq, "IKs.xs1", "IKs.xs2", "IKs.IKs", "INaL.INaL"],
                  log_interval=0.1)
    t = np.asarray(log[tq]); t = t - t[0]
    out = {k: np.asarray(log[k]) for k in ("IKs.xs1", "IKs.xs2", "IKs.IKs", "INaL.INaL")}
    out["v"] = np.asarray(log[vq])
    out["t"] = t
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cls", nargs="+", type=float, default=[2000, 1000, 600, 500, 400])
    p.add_argument("--step", type=float, default=0.1)
    p.add_argument("--prepace", type=int, default=300)
    args = p.parse_args()

    out = OUTPUT_DIR / "iks_gating"
    out.mkdir(parents=True, exist_ok=True)
    model = load_ord(); base = base_values(model)
    grid = np.arange(0.0, 350.0, 2.0)      # window inside the shortest beat
    report = {"cls": args.cls, "step": args.step, "prepace": args.prepace, "sexes": {}}

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    ax_gate, ax_shape, ax_sens = axes

    for sex in SEXES:
        col = SEX_COLORS[sex]
        entry = {"gating": {}, "shape": {}}
        for cl in args.cls:
            per_layer = {}
            for layer in LAYERS:
                r = run(model, base, sex, layer, cl, args.prepace)
                xs1, xs2 = r["IKs.xs1"], r["IKs.xs2"]
                per_layer[layer] = {
                    "xs1_end_diastolic": float(xs1[-1]),
                    "xs2_end_diastolic": float(xs2[-1]),
                    "xs1_peak": float(xs1.max()),
                    "iks_peak_A_per_F": float(r["IKs.IKs"].max()),
                    "iks_charge": float(np.trapezoid(r["IKs.IKs"], r["t"])),
                }
            entry["gating"][str(int(cl))] = per_layer

            # sensitivity time course in the mid cell
            r0 = run(model, base, sex, "mid", cl, args.prepace)
            v0 = np.interp(grid, r0["t"] - STIM_AT, r0["v"])
            curves = {}
            for name in ("IKs", "INaL"):
                rp = run(model, base, sex, "mid", cl, args.prepace, {name: 1 + args.step})
                vp = np.interp(grid, rp["t"] - STIM_AT, rp["v"])
                curves[name] = (vp - v0) / np.log1p(args.step)
            a, b = curves["IKs"], curves["INaL"]
            cos = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
            entry["shape"][str(int(cl))] = {
                "angle_deg": float(np.degrees(np.arccos(np.clip(cos, -1, 1)))),
                "iks_norm": float(np.linalg.norm(a)), "inal_norm": float(np.linalg.norm(b)),
            }
            if cl in (1000.0, 400.0):
                ls = "-" if cl == 400 else ":"
                ax_sens.plot(grid, a, ls, color=col, lw=2,
                             label=f"{sex} I$_{{Ks}}$ {int(cl)} ms")
                ax_sens.plot(grid, b, ls, color=col, lw=1, alpha=0.5)
            print(f"  {sex} cl={cl:.0f}: xs1_end-diastolic(mid) "
                  f"{per_layer['mid']['xs1_end_diastolic']:.4f}, "
                  f"angle {entry['shape'][str(int(cl))]['angle_deg']:.1f} deg", flush=True)

        report["sexes"][sex] = entry
        bpm = [60000 / c for c in args.cls]
        ax_gate.plot(bpm, [entry["gating"][str(int(c))]["mid"]["xs1_end_diastolic"]
                           for c in args.cls], "o-", color=col, lw=2, ms=8,
                     mec="white", mew=2, label=sex.capitalize())
        ax_shape.plot(bpm, [entry["shape"][str(int(c))]["angle_deg"] for c in args.cls],
                      "o-", color=col, lw=2, ms=8, mec="white", mew=2,
                      label=sex.capitalize())

    (out / "iks_gating.json").write_text(json.dumps(report, indent=2))

    ax_gate.set_ylabel("xs1 at end of diastole, mid cell", fontsize=9)
    ax_gate.set_title("Does I$_{Ks}$ fail to deactivate?", loc="left", fontsize=10)
    ax_shape.set_ylabel("Angle between sensitivity curves (degrees)", fontsize=9)
    ax_shape.set_title("Mid cell alone, same quantity as the main figure", loc="left", fontsize=10)
    for ax in (ax_gate, ax_shape):
        ax.set_xlabel("Pacing rate (bpm)", fontsize=9)
        ax.legend(frameon=False, fontsize=9)
    ax_sens.set_xlabel("Time after stimulus (ms)", fontsize=9)
    ax_sens.set_ylabel("dV / dlog(g)  (mV)", fontsize=9)
    ax_sens.set_title("Sensitivity shape: thick I$_{Ks}$, thin late I$_{Na}$\n(dotted 1000 ms, solid 400 ms)",
                      loc="left", fontsize=10)
    ax_sens.axhline(0, color=GRID, lw=1)
    ax_sens.legend(frameon=False, fontsize=7.5, loc="lower right")
    for ax in axes:
        ax.grid(color=GRID)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "iks_gating.png", dpi=150, facecolor="white")
    print(f"\nwritten {out / 'iks_gating.json'} and iks_gating.png")
