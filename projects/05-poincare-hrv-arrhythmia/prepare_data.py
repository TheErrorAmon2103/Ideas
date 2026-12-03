#!/usr/bin/env python
"""Download MIT-BIH records, clean them, detect R-peaks, write RR tables and
Poincaré plots, and save a labelled beats dataset for training."""
import argparse
from pathlib import Path

from ecgpipe.config import DATA_DIR, DEFAULT_RECORDS, OUTPUT_DIR
from ecgpipe.download import download_records
from ecgpipe.prepare import build_dataset
from ecgpipe.rpeaks import DETECTORS


def add_prepare_args(p):
    p.add_argument("--records", nargs="+", default=DEFAULT_RECORDS,
                   help="MIT-BIH record names, e.g. 100 208 233 (default: %(default)s)")
    p.add_argument("--data-dir", type=Path, default=DATA_DIR)
    p.add_argument("--out-dir", type=Path, default=OUTPUT_DIR)
    p.add_argument("--channel", type=int, default=0, help="signal channel (0 = MLII on most records)")
    p.add_argument("--detector", choices=sorted(DETECTORS), default="pantompkins")
    p.add_argument("--notch", type=float, default=60.0, help="mains notch in Hz (0 to skip)")
    p.add_argument("--window-sec", type=float, default=300.0, help="windowed Poincaré plot length")
    p.add_argument("--context-beats", type=int, default=32,
                   help="RR intervals drawn into each beat's Poincaré image")
    p.add_argument("--skip-download", action="store_true")
    return p


def run_prepare(args):
    if not args.skip_download:
        download_records(args.records, args.data_dir)
    return build_dataset(args.records, args.out_dir / "beats_dataset.npz", n_context=args.context_beats,
                         data_dir=args.data_dir, out_dir=args.out_dir, channel=args.channel,
                         detector=args.detector, notch_hz=args.notch, window_s=args.window_sec)


if __name__ == "__main__":
    run_prepare(add_prepare_args(argparse.ArgumentParser(description=__doc__)).parse_args())
