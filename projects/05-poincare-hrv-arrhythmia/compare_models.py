#!/usr/bin/env python
"""Train each model kind with identical data, split and settings and compare them."""
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ecgpipe.config import OUTPUT_DIR
from ecgpipe.model import MODEL_KINDS
from ecgpipe.train import GRID, INK, INK_MUTED
from train_model import add_train_args, run_train

COLORS = {"resnet1d": "#2a78d6", "poincare": "#eb6834", "fusion": "#1baf7a"}


def plot_f1(results, out_path):
    classes = results[0]["class_names"]
    width = 0.8 / len(results)
    fig, ax = plt.subplots(figsize=(1.6 * len(classes) + 3, 4))
    for k, r in enumerate(results):
        f1 = [r["report"][c]["f1-score"] for c in classes]
        xs = np.arange(len(classes)) + (k - (len(results) - 1) / 2) * width
        ax.bar(xs, f1, width * 0.92, color=COLORS[r["model"]],
               label=f"{r['model']} (macro-F1 {r['test_macro_f1']:.3f})")
    ax.set_xticks(range(len(classes)), classes)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Test F1", color=INK_MUTED)
    ax.set_title("Per-class test F1", color=INK, loc="left")
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    parser = add_train_args(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--models", nargs="+", choices=MODEL_KINDS, default=list(MODEL_KINDS))
    parser.add_argument("--comparison-out", type=Path, default=OUTPUT_DIR / "comparison")
    args = parser.parse_args()
    out = args.comparison_out
    out.mkdir(parents=True, exist_ok=True)
    results = []
    train_out, model_path = args.train_out, args.model_path
    for kind in args.models:
        print(f"\n=== {kind} ===")
        # Per-model training outputs go next to the comparison so runs with
        # different --comparison-out (e.g. seeds) do not overwrite each other.
        args.train_out = train_out / kind if train_out else out / kind
        args.model_path = model_path.parent / f"{model_path.stem}_{kind}.pt" if model_path else out / f"{kind}.pt"
        results.append(run_train(args, kind=kind))
    classes = results[0]["class_names"]
    if args.split == "record":
        note = (f"test records {' '.join(args.test_records)}; validation records "
                f"{' '.join(results[0]['val_records'])}")
    else:
        note = "random beat-level split (same patients in train and test)"
    lines = [f"Split: {note}. Class weighting: {args.class_weight}. Seed {args.seed}.", "",
             "| Model | Params | Accuracy | Macro-F1 | " + " | ".join(f"{c} Se / +P / F1" for c in classes) + " |",
             "|---|---|---|---|" + "---|" * len(classes)]
    for r in results:
        cells = [f"{r['report'][c]['recall']:.2f} / {r['report'][c]['precision']:.2f} / "
                 f"{r['report'][c]['f1-score']:.2f}" for c in classes]
        lines.append(f"| {r['model']} | {r['n_parameters']:,} | {r['test_accuracy']:.3f} | "
                     f"{r['test_macro_f1']:.3f} | " + " | ".join(cells) + " |")
    table = "\n".join(lines)
    (out / "comparison.md").write_text(table + "\n")
    (out / "comparison.json").write_text(json.dumps(
        [{k: r[k] for k in ("model", "n_parameters", "test_accuracy", "test_macro_f1", "best_epoch",
                            "best_val_macro_f1", "val_records", "report", "confusion_matrix")}
         for r in results], indent=2))
    plot_f1(results, out / "comparison_f1.png")
    print("\n" + table)
