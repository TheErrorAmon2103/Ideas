#!/usr/bin/env python
"""Figure: collinearity of I_Ks against late I_Na as a function of pacing rate.

Reads the two multi-rate runs in results/multirate/ and plots gamma and the
angle between the two sensitivity vectors against heart rate, for both sexes.
The 350 ms point is plotted hollow and annotated: it was rejected because the
male mid cell alternates by 12.1 ms there, and one logged beat cannot represent
an alternating AP (see docs/separability.md).
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path("results/multirate")
SEX_COLORS = {"male": "#2a78d6", "female": "#eb6834"}
SEX_LABEL = {"male": "Men", "female": "Women"}
REJECTED_CL = 350.0
GRID = "#e4e3df"
INK = "#52514e"


def load():
    """gamma and angle per sex per cycle length, from both runs."""
    out = {s: {} for s in SEX_COLORS}
    for f in sorted(RESULTS.glob("*.json")):
        d = json.loads(f.read_text())
        for sex, e in d["sexes"].items():
            for cl, v in e["single_rate"].items():
                cl = float(cl)
                rec = (v["gamma_pair"], e["angle_deg"][str(int(cl))])
                if cl in out[sex]:
                    prev = out[sex][cl]
                    assert abs(prev[0] - rec[0]) < 1e-9, \
                        f"{sex} cl={cl}: runs disagree, gamma {prev[0]} vs {rec[0]}"
                out[sex][cl] = rec
    return out


if __name__ == "__main__":
    data = load()
    fig, (ax_g, ax_a) = plt.subplots(1, 2, figsize=(11, 4.2))

    # practical non-identifiability band (Brun et al.)
    ax_g.axhspan(10, 15, color="#f0efec", zorder=0)
    ax_g.text(23, 12.5, "practically non-identifiable", fontsize=8, color=INK,
              ha="left", va="center", zorder=1)
    ax_a.axhline(180, color=GRID, lw=2, zorder=0)
    ax_a.text(23, 177, "antiparallel", fontsize=8, color=INK, ha="left",
              va="top", zorder=1)

    for sex, series in data.items():
        cls = sorted(series, reverse=True)
        kept = [c for c in cls if c != REJECTED_CL]
        col = SEX_COLORS[sex]
        for ax, j in ((ax_g, 0), (ax_a, 1)):
            x = [60000 / c for c in kept]
            y = [series[c][j] for c in kept]
            ax.plot(x, y, "-", color=col, lw=2, zorder=3)
            ax.plot(x, y, "o", color=col, ms=8, mec="white", mew=2, zorder=4)
            if REJECTED_CL in series:
                xr, yr = 60000 / REJECTED_CL, series[REJECTED_CL][j]
                ax.plot([x[-1], xr], [y[-1], yr], ":", color=col, lw=1.5, zorder=2)
                ax.plot([xr], [yr], "o", mfc="white", mec=col, mew=2, ms=8, zorder=4)
            if j == 0:
                ax.plot([], [], "o-", color=col, lw=2, ms=8, mec="white", mew=2,
                        label=SEX_LABEL[sex])

    # the rejected cycle length, marked once for both series
    rej_bpm = 60000 / REJECTED_CL
    ax_g.text(rej_bpm, 7.0, "350 ms\nrejected\n(alternans)", fontsize=8, color=INK,
              ha="center", va="center", zorder=5)
    ax_a.text(rej_bpm, 100, "350 ms\nrejected\n(alternans)", fontsize=8, color=INK,
              ha="center", va="center", zorder=5)

    ticks = sorted({60000 / c for s in data.values() for c in s})
    labels = [f"{int(round(t))}\n{int(round(60000 / t))} ms" for t in ticks]
    for ax, ylab, title in (
            (ax_g, "Collinearity index γ", "Separability of I$_{Ks}$ and late I$_{Na}$ (LQT1 vs LQT3)"),
            (ax_a, "Angle between sensitivity\nvectors (degrees)", "Why: the two vectors rotate apart")):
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
    for ax in (ax_g, ax_a):
        ax.axvspan(162, 180, color="#f7f4ef", zorder=0)
        ax.set_xlim(20, 180)
    ax_g.legend(frameon=False, loc="lower left", fontsize=9)
    ax_a.legend(handles=ax_g.get_legend_handles_labels()[0], frameon=False,
                loc="lower left", fontsize=9)

    fig.tight_layout()
    out = Path("results/multirate/gamma_vs_rate.png")
    fig.savefig(out, dpi=150, facecolor="white")
    print(f"written {out}")
    for sex, series in data.items():
        print(f"  {sex}: " + ", ".join(
            f"{int(c)}ms γ={series[c][0]:.2f}" + ("*" if c == REJECTED_CL else "")
            for c in sorted(series, reverse=True)))
