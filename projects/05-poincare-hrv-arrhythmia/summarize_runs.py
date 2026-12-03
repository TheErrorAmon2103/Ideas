#!/usr/bin/env python
"""Aggregate several comparison runs (e.g. different seeds) into mean ± SD tables.

Each run directory must contain <model>/metrics.json, as written by
compare_models.py (or train_model.py with --train-out <run>/<model>).
"""
import argparse
import json
from pathlib import Path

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
    print(table)


if __name__ == "__main__":
    main()
