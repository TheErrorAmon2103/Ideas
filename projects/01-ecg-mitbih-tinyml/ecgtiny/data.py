"""Download MIT-BIH, filter the signal, and cut annotated beats into fixed windows.

Evaluation follows the de Chazal et al. (2004) *inter-patient* split (DS1 train / DS2 test),
so no patient appears in both sets. Random beat-level splits leak patient morphology and
report inflated (~99%) accuracy that does not hold on new people.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy.signal import butter, filtfilt, resample

FS = 360  # MIT-BIH sampling rate (Hz)
TARGET_FS = 128  # rate the model sees; cheap enough for a Cortex-M4
PRE_S, POST_S = 0.25, 0.40  # window around the R-peak (s)
BEAT_LEN = int(round((PRE_S + POST_S) * TARGET_FS))  # 83 samples

# Paced records (102, 104, 107, 217) are excluded, as AAMI EC57 recommends.
DS1 = [101, 106, 108, 109, 112, 114, 115, 116, 118, 119, 122, 124, 201, 203, 205,
       207, 208, 209, 215, 220, 223, 230]
DS2 = [100, 103, 105, 111, 113, 117, 121, 123, 200, 202, 210, 212, 213, 214, 219,
       221, 222, 228, 231, 232, 233, 234]

# MIT-BIH beat symbol -> AAMI class
AAMI = {
    "N": "N", "L": "N", "R": "N", "e": "N", "j": "N",
    "A": "S", "a": "S", "J": "S", "S": "S",
    "V": "V", "E": "V",
    "F": "F",
    "/": "Q", "f": "Q", "Q": "Q",
}
CLASSES = ["N", "S", "V", "F", "Q"]


def download(data_dir: Path) -> None:
    import wfdb

    data_dir.mkdir(parents=True, exist_ok=True)
    if not (data_dir / "100.hea").exists():
        wfdb.dl_database("mitdb", str(data_dir))


def bandpass(x: np.ndarray, fs: float = FS, lo: float = 0.5, hi: float = 40.0) -> np.ndarray:
    """0.5-40 Hz zero-phase Butterworth: removes baseline wander and mains/EMG noise."""
    b, a = butter(3, [lo / (fs / 2), hi / (fs / 2)], btype="band")
    return filtfilt(b, a, x)


def load_record(rec: int, data_dir: Path, return_pos: bool = False):
    """Return beats (n, 2, BEAT_LEN), RR features (n, 5) and AAMI labels (n,) for one record."""
    import wfdb

    path = str(data_dir / str(rec))
    sig = wfdb.rdrecord(path, channels=[0]).p_signal[:, 0]  # MLII lead
    ann = wfdb.rdann(path, "atr")
    sig = bandpass(sig)

    keep = [i for i, s in enumerate(ann.symbol) if s in AAMI]
    r = np.asarray(ann.sample)[keep]
    sym = [ann.symbol[i] for i in keep]

    rr = np.diff(r) / FS
    pre_rr = np.concatenate([[rr[0]], rr])
    post_rr = np.concatenate([rr, [rr[-1]]])
    # Local average of the previous 10 RR intervals and the record-wide mean,
    # so features are relative to *this* patient's rhythm.
    local = np.array([pre_rr[max(0, i - 10): i + 1].mean() for i in range(len(pre_rr))])
    global_mean = pre_rr.mean()

    pre, post = int(PRE_S * FS), int(POST_S * FS)
    beats, feats, labels, pos = [], [], [], []
    for i, (ri, s) in enumerate(zip(r, sym)):
        if ri - pre < 0 or ri + post > len(sig):
            continue
        w = resample(sig[ri - pre: ri + post], BEAT_LEN)
        w = (w - w.mean()) / (w.std() + 1e-6)
        beats.append(w)
        feats.append([
            pre_rr[i] / local[i],          # prematurity vs. recent rhythm (key for S beats)
            post_rr[i] / local[i],         # compensatory pause after an ectopic beat
            pre_rr[i] / post_rr[i],        # short-long pattern
            pre_rr[i] / global_mean,
            local[i] / global_mean,
        ])
        labels.append(CLASSES.index(AAMI[s]))
        pos.append(ri)
    beats = np.asarray(beats, np.float32)
    # Patient template: median beat of the record. Morphology is fed to the model as
    # (beat, beat - template), so it learns "how unusual is this beat *for this person*".
    # On a device this is a running median over recent beats.
    template = np.median(beats, axis=0, keepdims=True)
    beats = np.stack([beats, beats - template], axis=1)  # (n, 2, BEAT_LEN)
    out = (beats, np.asarray(feats, np.float32), np.asarray(labels, np.int64))
    return out + (np.asarray(pos), sig) if return_pos else out


def build_split(records, data_dir: Path):
    parts = [load_record(r, data_dir) for r in records]
    return tuple(np.concatenate(p) for p in zip(*parts))


def load_dataset(data_dir: Path, cache: Path):
    """Return (Xtr, Ftr, ytr, Xte, Fte, yte), caching to an .npz."""
    if cache.exists():
        d = np.load(cache)
        return tuple(d[k] for k in ["Xtr", "Ftr", "ytr", "Xte", "Fte", "yte"])
    download(data_dir)
    Xtr, Ftr, ytr = build_split(DS1, data_dir)
    Xte, Fte, yte = build_split(DS2, data_dir)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, Xtr=Xtr, Ftr=Ftr, ytr=ytr, Xte=Xte, Fte=Fte, yte=yte)
    return Xtr, Ftr, ytr, Xte, Fte, yte
