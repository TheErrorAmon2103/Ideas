"""Train and evaluate both models on the MIT-BIH inter-patient split.

    python train.py                # everything
    python train.py --model cnn    # just the CNN
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from ecgtiny.data import CLASSES, load_dataset
from ecgtiny.metrics import report, to_markdown
from ecgtiny.models import TinyECGNet, n_params, xgb_features

ROOT = Path(__file__).parent
RESULTS = ROOT / "results"


def sample_weights(y: np.ndarray) -> np.ndarray:
    """Per-sample weights proportional to 1/sqrt(class frequency), mean 1."""
    w = np.asarray(_per_class_w(y))[y]
    return w / w.mean()


def train_cnn(Xtr, Ftr, ytr, Xte, Fte, epochs: int, seed: int):
    torch.manual_seed(seed)
    np.random.seed(seed)
    mu, sd = Ftr.mean(0), Ftr.std(0) + 1e-6
    model = TinyECGNet()
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    loss_fn = nn.CrossEntropyLoss(weight=torch.tensor(_per_class_w(ytr), dtype=torch.float32))
    X, F, y = map(torch.from_numpy, (Xtr, (Ftr - mu) / sd, ytr))
    for ep in range(epochs):
        model.train()
        perm = torch.randperm(len(y))
        total = 0.0
        for i in range(0, len(y), 256):
            idx = perm[i: i + 256]
            xb = X[idx] * (1 + 0.1 * torch.randn(len(idx), 1, 1))  # amplitude jitter
            xb = xb + 0.05 * torch.randn_like(xb)  # noise
            loss = loss_fn(model(xb, F[idx]), y[idx])
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item() * len(idx)
        sched.step()
        print(f"  epoch {ep + 1:2d}/{epochs} loss {total / len(y):.4f}")
    model.eval()
    norm = (mu, sd)
    with torch.no_grad():
        pred = model(torch.from_numpy(Xte), torch.from_numpy((Fte - mu) / sd)).argmax(1).numpy()
    return model, norm, pred


def _per_class_w(y: np.ndarray) -> list[float]:
    counts = np.bincount(y, minlength=len(CLASSES)).astype(float)
    w = 1.0 / np.sqrt(np.maximum(counts, 1))
    return (w / w.min()).tolist()


def train_xgb(Xtr, Ftr, ytr, Xte, Fte, seed: int):
    from xgboost import XGBClassifier

    clf = XGBClassifier(n_estimators=150, max_depth=4, learning_rate=0.1, subsample=0.8,
                        colsample_bytree=0.8, tree_method="hist", random_state=seed, n_jobs=4)
    clf.fit(xgb_features(Xtr, Ftr), ytr, sample_weight=sample_weights(ytr))
    pred = clf.predict(xgb_features(Xte, Fte))
    n_nodes = int(clf.get_booster().trees_to_dataframe().shape[0])
    return clf, pred, n_nodes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["cnn", "xgb", "all"], default="all")
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    Xtr, Ftr, ytr, Xte, Fte, yte = load_dataset(ROOT / "data" / "mitdb", ROOT / "data" / "beats.npz")
    print("train (DS1):", dict(zip(CLASSES, np.bincount(ytr, minlength=5).tolist())))
    print("test  (DS2):", dict(zip(CLASSES, np.bincount(yte, minlength=5).tolist())))
    RESULTS.mkdir(exist_ok=True)
    out = {}

    if args.model in ("cnn", "all"):
        t = time.time()
        model, (mu, sd), pred = train_cnn(Xtr, Ftr, ytr, Xte, Fte, args.epochs, args.seed)
        out["cnn"] = report(yte, pred) | {"params": n_params(model),
                                           "train_seconds": round(time.time() - t, 1)}
        torch.save({"state_dict": model.state_dict(), "rr_mean": mu, "rr_std": sd},
                   RESULTS / "tiny_cnn.pt")
    if args.model in ("xgb", "all"):
        t = time.time()
        clf, pred, n_nodes = train_xgb(Xtr, Ftr, ytr, Xte, Fte, args.seed)
        out["xgb"] = report(yte, pred) | {"tree_nodes": n_nodes,
                                           "train_seconds": round(time.time() - t, 1)}
        clf.save_model(RESULTS / "xgb.json")

    for k, v in out.items():
        print(to_markdown(k, v))
        (RESULTS / f"metrics_{k}.json").write_text(json.dumps(v, indent=2))


if __name__ == "__main__":
    main()
