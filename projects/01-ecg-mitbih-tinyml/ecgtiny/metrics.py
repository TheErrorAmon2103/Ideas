"""AAMI-style metrics: per-class sensitivity / PPV / F1 plus macro F1."""
from __future__ import annotations

import numpy as np
from sklearn.metrics import confusion_matrix

from .data import CLASSES


def report(y_true, y_pred) -> dict:
    cm = confusion_matrix(y_true, y_pred, labels=range(len(CLASSES)))
    out = {"accuracy": float(np.trace(cm) / cm.sum()), "confusion_matrix": cm.tolist(),
           "per_class": {}}
    f1s = []
    for i, c in enumerate(CLASSES):
        tp = cm[i, i]
        se = tp / cm[i].sum() if cm[i].sum() else float("nan")
        ppv = tp / cm[:, i].sum() if cm[:, i].sum() else 0.0
        f1 = 2 * se * ppv / (se + ppv) if (se + ppv) else 0.0
        out["per_class"][c] = {"support": int(cm[i].sum()), "sensitivity": float(se),
                               "ppv": float(ppv), "f1": float(f1)}
        if c in ("N", "S", "V"):  # F and Q are tiny in DS2; AAMI papers focus on these
            f1s.append(f1)
    out["macro_f1_NSV"] = float(np.mean(f1s))
    return out


def to_markdown(name: str, r: dict) -> str:
    lines = [f"### {name}", "",
             f"Accuracy {r['accuracy']:.3f} · macro-F1 (N,S,V) {r['macro_f1_NSV']:.3f}", "",
             "| Class | Support | Sensitivity | PPV | F1 |", "|---|---|---|---|---|"]
    for c, m in r["per_class"].items():
        lines.append(f"| {c} | {m['support']} | {m['sensitivity']:.3f} | {m['ppv']:.3f} | {m['f1']:.3f} |")
    return "\n".join(lines) + "\n"
