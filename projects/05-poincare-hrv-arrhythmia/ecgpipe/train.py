"""Train and evaluate a beat classifier on the dataset written by ``prepare_data.py``."""
import json
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from .config import AAMI_CLASSES
from .model import ArrhythmiaNet

INK, INK_MUTED, GRID = "#1f1f1d", "#6b6a66", "#e4e3df"
SERIES = ["#2a78d6", "#eb6834"]


def pick_device(name="auto"):
    if name != "auto":
        return torch.device(name)
    if torch.cuda.is_available():
        return torch.device("cuda")
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def set_seed(seed):
    np.random.seed(seed)
    torch.manual_seed(seed)


def pick_val_records(y, records, seed, frac=0.2, min_train_share=0.7, n_trials=500):
    """Choose whole training records to hold out for validation.

    Validation must come from patients the model never trains on, otherwise early
    stopping rewards memorising a patient's beats. Random record subsets are tried;
    a subset is valid if training keeps at least ``min_train_share`` of every
    class, and the best one covers the most classes with >= 10 validation beats
    while holding out close to ``frac`` of the beats.
    """
    rng = np.random.default_rng(seed)
    names = np.unique(records)
    classes = np.unique(y)
    total = {c: (y == c).sum() for c in classes}
    best, best_score = None, None
    for _ in range(n_trials):
        chosen = []
        held = np.zeros(len(y), bool)
        for r in rng.permutation(names):
            if held.mean() >= frac:
                break
            mask = held | (records == r)
            if all((y[~mask] == c).sum() >= min_train_share * total[c] for c in classes):
                chosen.append(r)
                held = mask
        if not chosen:
            continue
        score = (sum((y[held] == c).sum() >= 10 for c in classes), -abs(held.mean() - frac))
        if best_score is None or score > best_score:
            best, best_score = chosen, score
    if best is None:
        raise ValueError("Could not find validation records; pass --val-records explicitly.")
    return sorted(str(r) for r in best)


def split_indices(y, records, split, test_records, seed, val_records=None, val_frac=0.15, test_frac=0.15):
    """Return (train, val, test) index arrays and the validation records (or None).

    "random": stratified beat-level split (beats of one patient land in every
    set, so scores are optimistic). "record": the test set is whole records
    (``test_records``) and validation is whole records from the rest.
    """
    idx = np.arange(len(y))
    if split == "record":
        if not test_records:
            raise ValueError("--split record needs --test-records")
        test_mask = np.isin(records, [str(r) for r in test_records])
        if not test_mask.any():
            raise ValueError(f"None of the test records {test_records} are in the dataset")
        if test_mask.all():
            raise ValueError("Every record is a test record; nothing left to train on")
        rest = idx[~test_mask]
        if val_records is None:
            val_records = pick_val_records(y[rest], records[rest], seed)
        val_mask = np.isin(records[rest], [str(r) for r in val_records])
        if not val_mask.any() or val_mask.all():
            raise ValueError(f"Validation records {val_records} leave no train or no val beats")
        return rest[~val_mask], rest[val_mask], idx[test_mask], list(val_records)
    if split != "random":
        raise ValueError(f"Unknown split {split!r}")
    tr, te = train_test_split(idx, test_size=test_frac, stratify=y, random_state=seed)
    tr, va = train_test_split(tr, test_size=val_frac / (1 - test_frac), stratify=y[tr], random_state=seed)
    return tr, va, te, None


def class_weights(counts, mode="sqrt"):
    """Loss weights from training class counts.

    "inverse" (1/n) equalises classes but makes rare-class errors so costly that a
    model floods them with false positives; "sqrt" (1/sqrt(n)) is a milder
    compromise. Weights are scaled so the average weight per training beat is 1.
    """
    counts = np.asarray(counts, float)
    if mode == "none":
        w = np.ones_like(counts)
    elif mode == "inverse":
        w = 1.0 / np.maximum(counts, 1)
    elif mode == "sqrt":
        w = 1.0 / np.sqrt(np.maximum(counts, 1))
    else:
        raise ValueError(f"Unknown class weighting {mode!r}")
    return w * counts.sum() / (w * counts).sum()


def augment(x, ctx):
    """Random gain, noise and small time shifts on the waveform; mild RR jitter."""
    b = x.shape[0]
    x = x * torch.empty(b, 1, 1, device=x.device).uniform_(0.85, 1.15)
    x = x + 0.03 * torch.randn_like(x)
    shift = int(torch.randint(-5, 6, (1,)))
    if shift:
        x = torch.roll(x, shift, dims=-1)
    ctx = ctx * (1 + 0.02 * torch.randn_like(ctx))
    return x, ctx


def run_epoch(model, loader, device, criterion, optimizer=None):
    training = optimizer is not None
    model.train(training)
    total_loss, preds, targets = 0.0, [], []
    with torch.set_grad_enabled(training):
        for xb, rb, cb, yb in loader:
            xb, rb, cb, yb = xb.to(device), rb.to(device), cb.to(device), yb.to(device)
            if training:
                xb, cb = augment(xb, cb)
            logits = model(xb, rb, cb)
            loss = criterion(logits, yb)
            if training:
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
            total_loss += loss.item() * len(yb)
            preds.append(logits.argmax(1).cpu().numpy())
            targets.append(yb.cpu().numpy())
    preds, targets = np.concatenate(preds), np.concatenate(targets)
    return total_loss / len(targets), accuracy_score(targets, preds), preds, targets


def _style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK_MUTED)
    ax.tick_params(colors=INK_MUTED)
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def plot_history(history, out_path):
    epochs = range(1, len(history["train_loss"]) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    panels = [("Loss", "train_loss", "val_loss"), ("Validation macro-F1 / accuracy", "train_acc", "val_f1")]
    for ax, (title, a, b) in zip(axes, panels):
        _style(ax)
        ax.plot(epochs, history[a], color=SERIES[0], lw=2, label=a.replace("_", " "))
        ax.plot(epochs, history[b], color=SERIES[1], lw=2, label=b.replace("_", " "))
        ax.set_title(title, color=INK, loc="left")
        ax.set_xlabel("Epoch", color=INK_MUTED)
        ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_confusion(cm, class_names, out_path, title="Test confusion matrix (row-normalised)"):
    norm = cm / np.maximum(cm.sum(1, keepdims=True), 1)
    fig, ax = plt.subplots(figsize=(1.1 * len(class_names) + 2.5, 1.1 * len(class_names) + 1.8))
    ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(class_names)):
        for j in range(len(class_names)):
            ax.text(j, i, f"{norm[i, j]:.2f}\n({cm[i, j]})", ha="center", va="center", fontsize=8,
                    color="white" if norm[i, j] > 0.6 else INK)
    ax.set_xticks(range(len(class_names)), class_names)
    ax.set_yticks(range(len(class_names)), class_names)
    ax.set_xlabel("Predicted", color=INK_MUTED)
    ax.set_ylabel("True", color=INK_MUTED)
    ax.set_title(title, color=INK, loc="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def train(dataset_path, out_dir, model_path, kind="fusion", epochs=20, batch_size=128, lr=1e-3,
          weight_decay=1e-4, split="random", test_records=None, val_records=None, min_class_count=10,
          patience=6, seed=42, device="auto", use_rr=True, class_weight="sqrt", use_template=True):
    out_dir, model_path = Path(out_dir), Path(model_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    set_seed(seed)
    device = pick_device(device)

    data = np.load(dataset_path, allow_pickle=False)
    if "ctx" not in data or "template" not in data:
        raise ValueError(f"{dataset_path} was built by an older version; re-run prepare_data.py")
    X, rr, ctx, y = data["X"], data["rr"], data["ctx"], data["y"]
    records = data["record"].astype(str)
    if use_template:
        X = np.concatenate([X, data["template"]], axis=1)
    if not use_rr:
        rr = np.zeros((len(y), 0), np.float32)

    counts = np.bincount(y, minlength=len(AAMI_CLASSES))
    kept = [c for c in range(len(AAMI_CLASSES)) if counts[c] >= min_class_count]
    dropped = [AAMI_CLASSES[c] for c in range(len(AAMI_CLASSES)) if 0 < counts[c] < min_class_count]
    mask = np.isin(y, kept)
    X, rr, ctx, y, records = X[mask], rr[mask], ctx[mask], y[mask], records[mask]
    y = np.searchsorted(kept, y)
    class_names = [AAMI_CLASSES[c] for c in kept]
    if len(class_names) < 2:
        raise ValueError("Need at least two classes with enough beats; add more records")
    if dropped:
        print(f"Dropping classes with < {min_class_count} beats: {dropped}")

    tr, va, te, val_records = split_indices(y, records, split, test_records, seed, val_records)
    print(f"Split '{split}': train {len(tr)}, val {len(va)}, test {len(te)} beats")
    if val_records:
        print(f"Validation records: {' '.join(val_records)}")
    for name, part in (("train", tr), ("val", va), ("test", te)):
        c = np.bincount(y[part], minlength=len(class_names))
        print(f"  {name:5s} " + "  ".join(f"{n}:{k}" for n, k in zip(class_names, c)))

    def loader(part, shuffle):
        ds = TensorDataset(torch.from_numpy(X[part]), torch.from_numpy(rr[part]),
                           torch.from_numpy(ctx[part]), torch.from_numpy(y[part]))
        return DataLoader(ds, batch_size=batch_size, shuffle=shuffle)

    train_loader, val_loader, test_loader = loader(tr, True), loader(va, False), loader(te, False)

    weights = class_weights(np.bincount(y[tr], minlength=len(class_names)), class_weight)
    print("Class weights: " + "  ".join(f"{n}:{w:.2f}" for n, w in zip(class_names, weights)))
    model = ArrhythmiaNet(len(class_names), kind=kind, n_rr_features=rr.shape[1],
                          in_channels=X.shape[1]).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"Model '{kind}' on {device}: {n_params:,} parameters")
    criterion = nn.CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float32, device=device))
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)

    config = {"kind": kind, "n_classes": len(class_names), "n_rr_features": rr.shape[1],
              "class_names": class_names, "input_length": X.shape[-1], "in_channels": X.shape[1],
              "n_context": ctx.shape[1] - 1}
    history = {k: [] for k in ("train_loss", "train_acc", "val_loss", "val_acc", "val_f1")}
    best_f1, best_epoch, stale = -1.0, 0, 0
    for epoch in range(1, epochs + 1):
        t0 = time.time()
        tl, ta, _, _ = run_epoch(model, train_loader, device, criterion, optimizer)
        vl, vacc, vp, vt = run_epoch(model, val_loader, device, criterion)
        scheduler.step()
        # Macro-F1 over the classes present in validation: accuracy alone would
        # reward predicting "N" for everything.
        vf1 = f1_score(vt, vp, labels=np.unique(vt), average="macro", zero_division=0)
        for k, v in zip(history, (tl, ta, vl, vacc, vf1)):
            history[k].append(float(v))
        print(f"epoch {epoch:3d} | train loss {tl:.4f} acc {ta:.3f} | "
              f"val loss {vl:.4f} acc {vacc:.3f} macro-F1 {vf1:.3f} | {time.time() - t0:.1f}s")
        if vf1 > best_f1:
            best_f1, best_epoch, stale = vf1, epoch, 0
            torch.save({"state_dict": model.state_dict(), "config": config}, model_path)
        else:
            stale += 1
            if stale >= patience:
                print(f"Early stopping: no val macro-F1 gain for {patience} epochs")
                break

    model.load_state_dict(torch.load(model_path, map_location=device)["state_dict"])
    _, test_acc, tp, tt = run_epoch(model, test_loader, device, criterion)
    labels = list(range(len(class_names)))
    present = np.unique(tt)
    report_txt = classification_report(tt, tp, labels=labels, target_names=class_names, zero_division=0)
    report = classification_report(tt, tp, labels=labels, target_names=class_names, zero_division=0,
                                   output_dict=True)
    test_f1 = f1_score(tt, tp, labels=present, average="macro", zero_division=0)
    cm = confusion_matrix(tt, tp, labels=labels)
    print(f"\nBest epoch {best_epoch} (val macro-F1 {best_f1:.3f})")
    print(f"Test accuracy {test_acc:.4f}, macro-F1 over present classes {test_f1:.4f}\n{report_txt}")

    plot_history(history, out_dir / "training_curves.png")
    plot_confusion(cm, class_names, out_dir / "confusion_matrix.png",
                   title=f"{kind}: test confusion matrix (row-normalised)")
    metrics = {
        "model": kind, "n_parameters": n_params, "split": split,
        "test_records": [str(r) for r in test_records] if test_records else None,
        "val_records": val_records, "class_weight": class_weight, "use_template": use_template,
        "class_names": class_names, "dropped_classes": dropped, "best_epoch": best_epoch,
        "best_val_macro_f1": best_f1, "test_macro_f1": test_f1, "test_accuracy": test_acc,
        "confusion_matrix": cm.tolist(), "report": report, "history": history,
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))
    (out_dir / "classification_report.txt").write_text(report_txt)
    print(f"Saved model to {model_path} and results to {out_dir}")
    return metrics
