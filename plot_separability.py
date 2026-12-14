#!/usr/bin/env python
"""Figure: collinearity of I_Ks against late I_Na as a function of pacing rate.

Reads the multi-rate runs in results/multirate/ and plots gamma and the angle
between the two sensitivity vectors against heart rate, for both sexes.

Points that fail the phase test are plotted hollow on a dotted connector and
are not part of the curve. A point fails when the sensitivity computed from
even beats does not match the one computed from odd beats, which means the
perturbation flipped the alternans phase and the apparent sensitivity is that
phase shift. Two points fail, both in men: 400 ms (even/odd r = 0.38 for I_Ks,
-0.72 for late I_Na) and 350 ms (12.1 ms alternans). Female 400 ms passes at
r = 0.9999 and is real. See docs/separability.md.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path("results/multirate")
SEX_COLORS = {"male": "#2a78d6", "female": "#eb6834"}
SEX_LABEL = {"male": "Men", "female": "Women"}
# cycle lengths whose sensitivity depends on which beat was logged
REJECTED = {"male": {400.0, 350.0}, "female": {350.0}}
# multi-rate stacked results, over accepted rates only
STACKED = {"male": (5.09, "2000/1000/600"), "female": (3.84, "2000/1000/600/400")}
GRID = "#e4e3df"
INK = "#52514e"


def load():
    out = {s: {} for s in SEX_COLORS}
    for f in sorted(RESULTS.glob("*.json")):
        d = json.loads(f.read_text())
        for sex, e in d["sexes"].items():
            for cl, v in e["single_rate"].items():
                cl = float(cl)
                rec = (v["gamma_pair"], e["angle_deg"][str(int(cl))])
                if cl in out[sex]:
                    assert abs(out[sex][cl][0] - rec[0]) < 1e-9, \
                        f"{sex} cl={cl}: runs disagree on gamma"
                out[sex][cl] = rec
    return out


if __name__ == "__main__":
    data = load()
    fig, (ax_g, ax_a) = plt.subplots(1, 2, figsize=(11.5, 4.4))

    ax_g.axhspan(10, 15, color="#f0efec", zorder=0)
    ax_g.text(23, 12.6, "practically non-identifiable", fontsize=8, color=INK,
              ha="left", va="center", zorder=1)
    ax_a.axhline(180, color=GRID, lw=2, zorder=0)
    ax_a.text(23, 177, "antiparallel", fontsize=8, color=INK, ha="left",
              va="top", zorder=1)

    for sex, series in data.items():
        col = SEX_COLORS[sex]
        cls = sorted(series, reverse=True)
        kept = [c for c in cls if c not in REJECTED[sex]]
        for ax, j in ((ax_g, 0), (ax_a, 1)):
            x = [60000 / c for c in kept]
            y = [series[c][j] for c in kept]
            ax.plot(x, y, "-", color=col, lw=2, zorder=3)
            ax.plot(x, y, "o", color=col, ms=8, mec="white", mew=2, zorder=4)
            prev = (x[-1], y[-1])
            for c in sorted(REJECTED[sex], reverse=True):
                if c not in series:
                    continue
                xr, yr = 60000 / c, series[c][j]
                ax.plot([prev[0], xr], [prev[1], yr], ":", color=col, lw=1.4, zorder=2)
                ax.plot([xr], [yr], "o", mfc="white", mec=col, mew=2.2, ms=9.5, zorder=5)
                prev = (xr, yr)
            if j == 0:
                ax.plot([], [], "o-", color=col, lw=2, ms=8, mec="white", mew=2,
                        label=SEX_LABEL[sex])

    # multi-rate stacked results, which are not single rates
    for sex, (g, which) in STACKED.items():
        ax_g.axhline(g, color=SEX_COLORS[sex], lw=1.2, ls=(0, (6, 4)), zorder=1)
        ax_g.text(20.5, g + 0.25, f"{SEX_LABEL[sex].lower()} stacked {which}  γ {g:.2f}",
                  fontsize=7.5, color=SEX_COLORS[sex], ha="left", va="bottom", zorder=5)

    ax_g.plot([], [], "o", mfc="white", mec=INK, mew=2.2, ms=9.5, ls="none",
              label="hollow: fails phase test")
    ax_g.text(178, 7.6, "hollow markers are not data:\nthe logged beat's alternans\nphase drives them, not the\nconductance",
              fontsize=7.5, color=INK, ha="right", va="center", zorder=5)

    ticks = sorted({60000 / c for s in data.values() for c in s})
    labels = [f"{int(round(t))}\n{int(round(60000 / t))} ms" for t in ticks]
    for ax, ylab, title in (
            (ax_g, "Collinearity index γ",
             "Separability of I$_{Ks}$ and late I$_{Na}$ (LQT1 vs LQT3)"),
            (ax_a, "Angle between sensitivity\nvectors (degrees)",
             "Why: how far the two vectors rotate apart")):
        ax.set_xticks(ticks, labels, fontsize=8)
        ax.set_xlabel("Pacing rate (bpm) and cycle length", fontsize=9)
        ax.set_ylabel(ylab, fontsize=9)
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_xlim(20, 180)
        ax.grid(color=GRID, zorder=0)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    ax_g.set_ylim(0, 16)
    ax_a.set_ylim(40, 190)
    ax_g.legend(frameon=False, loc="lower left", fontsize=8.5)
    ax_a.legend(handles=ax_g.get_legend_handles_labels()[0][:2], frameon=False,
                loc="lower left", fontsize=8.5)

    fig.tight_layout()
    out = RESULTS / "gamma_vs_rate.png"
    fig.savefig(out, dpi=150, facecolor="white")
    print(f"written {out}")
    for sex, series in data.items():
        print(f"  {sex}: " + ", ".join(
            f"{int(c)}ms γ={series[c][0]:.2f}" + ("*" if c in REJECTED[sex] else "")
            for c in sorted(series, reverse=True)) + "   (* fails phase test)")
