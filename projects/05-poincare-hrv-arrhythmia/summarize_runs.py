#!/usr/bin/env python
"""Aggregate several comparison runs (e.g. different seeds) into mean ± SD tables.

Each run directory must contain <model>/metrics.json, as written by
compare_models.py (or train_model.py with --train-out <run>/<model>).
"""
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ecgpipe.model import MODEL_KINDS


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs", nargs="+", type=Path)
    p.add_argument("--models", nargs="+", default=list(MODEL_KINDS))
    p.add_argument("--out", type=Path, default=Path("outputs/summary"))
    args = p.parse_args()

    rows, summary = [], {}
    for kind in args.models:
        ms = [json.loads((r / kind / "metrics.json").read_text()) for r in args.runs]
        classes = ms[0]["class_names"]

        def stat(get):
            vals = np.array([get(m) for m in ms], float)
            return float(vals.mean()), float(vals.std(ddof=1)) if len(vals) > 1 else 0.0, vals.tolist()

        s = {"n_runs": len(ms), "n_parameters": ms[0]["n_parameters"],
             "seeds_best_epoch": [m["best_epoch"] for m in ms],
             "val_records": [m["val_records"] for m in ms],
             "accuracy": stat(lambda m: m["test_accuracy"]),
             "macro_f1": stat(lambda m: m["test_macro_f1"])}
        for c in classes:
            for key, name in (("recall", "se"), ("precision", "ppv"), ("f1-score", "f1")):
                s[f"{c}_{name}"] = stat(lambda m, c=c, key=key: m["report"][c][key])
        summary[kind] = s
        cells = " | ".join(f"{s[c + '_se'][0]:.2f} / {s[c + '_ppv'][0]:.2f} / {s[c + '_f1'][0]:.2f}" for c in classes)
        rows.append(f"| {kind} | {s['n_parameters']:,} | {s['accuracy'][0]:.3f} ± {s['accuracy'][1]:.3f} | "
                    f"**{s['macro_f1'][0]:.3f} ± {s['macro_f1'][1]:.3f}** | "
                    + " / ".join(f"{v:.3f}" for v in s["macro_f1"][2]) + f" | {cells} |")
    header = ("| Model | Params | Accuracy | Macro-F1 (mean ± SD) | Macro-F1 per run | "
              + " | ".join(f"{c} Se / +P / F1" for c in classes) + " |\n"
              + "|---|---|---|---|---|" + "---|" * len(classes))
    table = header + "\n" + "\n".join(rows)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "summary.md").write_text(f"Runs: {', '.join(str(r) for r in args.runs)}\n\n{table}\n")
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2))
    plot_summary(summary, classes, args.out / "per_class_f1.png")
    print(table)


COLORS = {"resnet1d": "#2a78d6", "poincare": "#eb6834", "fusion": "#1baf7a"}


def plot_summary(summary, classes, out_path):
    """Per-class test F1, mean and SD over runs, plus each run as a dot."""
    kinds = list(summary)
    width = 0.8 / len(kinds)
    fig, ax = plt.subplots(figsize=(1.7 * len(classes) + 3, 4))
    for k, kind in enumerate(kinds):
        xs = np.arange(len(classes)) + (k - (len(kinds) - 1) / 2) * width
        mean = [summary[kind][f"{c}_f1"][0] for c in classes]
        sd = [summary[kind][f"{c}_f1"][1] for c in classes]
        ax.bar(xs, mean, width * 0.9, yerr=sd, capsize=3, color=COLORS.get(kind, "#52514e"),
               error_kw={"ecolor": "#52514e", "lw": 1},
               label=f"{kind} (macro-F1 {summary[kind]['macro_f1'][0]:.3f} ± {summary[kind]['macro_f1'][1]:.3f})")
        for x, c in zip(xs, classes):
            runs = summary[kind][f"{c}_f1"][2]
            ax.scatter([x] * len(runs), runs, s=9, color="#0b0b0b", zorder=3)
    ax.set_xticks(range(len(classes)), classes)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Test F1 (unseen patients)", color="#52514e")
    ax.set_title(f"Per-class F1, mean ± SD over {summary[kinds[0]]['n_runs']} seeds (dots = runs)",
                 loc="left", color="#0b0b0b")
    ax.grid(axis="y", color="#e4e3df")
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
