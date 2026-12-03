#!/usr/bin/env python
"""Classify every detected beat of a record with a trained model and write a CSV."""
import argparse
import csv
import time
from pathlib import Path

import numpy as np
import torch

from ecgpipe.beats import beat_labels, extract_beats
from ecgpipe.config import AAMI_CLASSES, DATA_DIR, MODEL_DIR, OUTPUT_DIR
from ecgpipe.download import download_records, load_record
from ecgpipe.model import ArrhythmiaNet
from ecgpipe.preprocess import clean_ecg
from ecgpipe.rpeaks import detect_rpeaks
from ecgpipe.train import pick_device


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record", required=True)
    p.add_argument("--data-dir", type=Path, default=DATA_DIR)
    p.add_argument("--model-path", type=Path, default=MODEL_DIR / "fusion.pt")
    p.add_argument("--channel", type=int, default=0)
    p.add_argument("--detector", default="pantompkins")
    p.add_argument("--device", default="auto")
    args = p.parse_args()

    device = pick_device(args.device)
    ckpt = torch.load(args.model_path, map_location=device)
    cfg = ckpt["config"]
    model = ArrhythmiaNet(cfg["n_classes"], kind=cfg["kind"], n_rr_features=cfg["n_rr_features"],
                          in_channels=cfg.get("in_channels", 1)).to(device)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()

    download_records([args.record], args.data_dir)
    raw, fs, ann, _ = load_record(args.record, args.data_dir, args.channel)
    clean = clean_ecg(raw, fs)
    peaks = detect_rpeaks(clean, fs, method=args.detector)
    labels = beat_labels(peaks, ann, fs)
    X, T, rr, ctx, y, beat_peaks = extract_beats(clean, fs, peaks, labels, length=cfg["input_length"],
                                                 n_context=cfg.get("n_context", 32), keep_unlabelled=True)
    if cfg.get("in_channels", 1) == 2:
        X = np.concatenate([X, T], axis=1)
    if cfg["n_rr_features"] == 0:
        rr = rr[:, :0]
    xb, rb, cb = (torch.from_numpy(a).to(device) for a in (X, rr, ctx))

    with torch.no_grad():
        model(xb[:1], rb[:1], cb[:1])                       # warm-up
        t0 = time.perf_counter()
        probs = torch.cat([model(xb[i:i + 512], rb[i:i + 512], cb[i:i + 512]).softmax(1)
                           for i in range(0, len(xb), 512)]).cpu().numpy()
        batched_ms = (time.perf_counter() - t0) * 1000 / max(len(xb), 1)
        n_single = min(200, len(xb))
        t0 = time.perf_counter()
        for i in range(n_single):
            model(xb[i:i + 1], rb[i:i + 1], cb[i:i + 1])
        single_ms = (time.perf_counter() - t0) * 1000 / max(n_single, 1)

    names = cfg["class_names"]
    pred = probs.argmax(1)
    out = OUTPUT_DIR / "predictions" / f"{args.record}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["r_peak_sample", "time_s", "predicted", "confidence", "reference"]
                   + [f"p_{n}" for n in names])
        for k in range(len(pred)):
            ref = AAMI_CLASSES[y[k]] if y[k] >= 0 else ""
            w.writerow([int(beat_peaks[k]), f"{beat_peaks[k] / fs:.3f}", names[pred[k]],
                        f"{probs[k, pred[k]]:.3f}", ref] + [f"{v:.4f}" for v in probs[k]])

    counts = {n: int((pred == i).sum()) for i, n in enumerate(names)}
    print(f"Record {args.record}: {len(pred)} beats classified with '{cfg['kind']}' -> {counts}")
    print(f"Inference on {device}: {single_ms:.2f} ms/beat one at a time, {batched_ms:.3f} ms/beat batched")
    known = np.array([y[k] >= 0 and AAMI_CLASSES[y[k]] in names for k in range(len(y))])
    if known.any():
        ref_idx = np.array([names.index(AAMI_CLASSES[y[k]]) for k in np.flatnonzero(known)])
        print(f"Agreement with reference annotations: {(pred[known] == ref_idx).mean():.1%} "
              f"of {known.sum()} labelled beats")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
