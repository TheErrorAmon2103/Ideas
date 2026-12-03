#!/usr/bin/env python
"""End to end: download -> clean -> R-peaks -> Poincaré plots -> train."""
import argparse

from prepare_data import add_prepare_args, run_prepare
from train_model import add_train_args, run_train

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, conflict_handler="resolve")
    add_train_args(parser)
    add_prepare_args(parser)
    args = parser.parse_args()
    args.dataset = run_prepare(args)
    run_train(args)
