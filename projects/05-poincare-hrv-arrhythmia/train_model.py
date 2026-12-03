#!/usr/bin/env python
"""Train a beat classifier (1D ResNet, Poincaré CNN or their fusion) on the
dataset written by prepare_data.py."""
import argparse
from pathlib import Path

from ecgpipe.config import MODEL_DIR, OUTPUT_DIR
from ecgpipe.model import MODEL_KINDS
from ecgpipe.train import train


def add_train_args(p):
    p.add_argument("--dataset", type=Path, default=OUTPUT_DIR / "beats_dataset.npz")
    p.add_argument("--model", choices=MODEL_KINDS, default="fusion")
    p.add_argument("--train-out", type=Path, default=None, help="default: outputs/training/<model>")
    p.add_argument("--model-path", type=Path, default=None, help="default: models/<model>.pt")
    p.add_argument("--epochs", type=int, default=20)
    p.add_argument("--batch-size", type=int, default=128)
    p.add_argument("--lr", type=float, default=1e-3)
    p.add_argument("--split", choices=["random", "record"], default="random",
                   help="random: beat-level split; record: hold out whole patients")
    p.add_argument("--test-records", nargs="+", default=None)
    p.add_argument("--val-records", nargs="+", default=None,
                   help="validation records for --split record (default: picked automatically)")
    p.add_argument("--class-weight", choices=["sqrt", "inverse", "none"], default="sqrt")
    p.add_argument("--min-class-count", type=int, default=10)
    p.add_argument("--patience", type=int, default=6)
    p.add_argument("--no-rr", action="store_true", help="do not feed RR features to the head")
    p.add_argument("--no-template", action="store_true", help="do not add the local median-beat channel")
    p.add_argument("--device", default="auto")
    p.add_argument("--seed", type=int, default=42)
    return p


def run_train(args, kind=None):
    kind = kind or args.model
    out = args.train_out or OUTPUT_DIR / "training" / kind
    model_path = args.model_path or MODEL_DIR / f"{kind}.pt"
    return train(args.dataset, out, model_path, kind=kind, epochs=args.epochs, batch_size=args.batch_size,
                 lr=args.lr, split=args.split, test_records=args.test_records, val_records=args.val_records,
                 min_class_count=args.min_class_count, patience=args.patience, seed=args.seed,
                 device=args.device, use_rr=not args.no_rr, class_weight=args.class_weight,
                 use_template=not args.no_template)


if __name__ == "__main__":
    run_train(add_train_args(argparse.ArgumentParser(description=__doc__)).parse_args())
