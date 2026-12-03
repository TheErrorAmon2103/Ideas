"""R-peak detection (biosppy), RR intervals and detector evaluation."""
import numpy as np
from biosppy.signals import ecg as bsp_ecg

from .config import AAMI_MAP

# Pan-Tompkins++ is the default: on the 13 hardest MIT-BIH records it found 98.5%
# of beats (Hamilton 95.7%) and missed 376 of 5,279 PVCs (Hamilton 1,051).
# biosppy's christov and ssf segmenters are left out: on record 100 the former
# found ~23% of beats and the latter needs a per-signal amplitude threshold.
DETECTORS = {
    "pantompkins": bsp_ecg.Pan_Tompkins_Plus_Plus_segmenter,
    "hamilton": bsp_ecg.hamilton_segmenter,
    "engzee": bsp_ecg.engzee_segmenter,
}


def snap_to_qrs(signal, rpeaks, fs, tol=0.05):
    """Move each detection to the largest absolute deflection within +/-``tol`` s,
    so beats with a negative QRS (common for PVCs) are centred on it too."""
    w = int(round(tol * fs))
    offsets = np.arange(-w, w + 1)
    idx = np.clip(np.asarray(rpeaks)[:, None] + offsets, 0, len(signal) - 1)
    return np.unique(idx[np.arange(len(idx)), np.argmax(np.abs(signal[idx]), axis=1)])


def detect_rpeaks(clean, fs, method="pantompkins", snap_tol=0.05):
    """Detect R-peaks on a cleaned ECG and snap each one to the QRS extremum."""
    if method not in DETECTORS:
        raise ValueError(f"Unknown detector {method!r}; choose from {sorted(DETECTORS)}")
    rpeaks = np.asarray(DETECTORS[method](signal=clean, sampling_rate=fs)["rpeaks"], dtype=np.int64)
    if len(rpeaks) == 0:
        return rpeaks
    return snap_to_qrs(clean, rpeaks, fs, snap_tol).astype(np.int64)


def rr_intervals(rpeaks, fs, min_rr=0.25, max_rr=2.0):
    """RR intervals in seconds plus a mask of physiologically plausible ones
    (default 0.25-2.0 s, i.e. 30-240 bpm)."""
    rr = np.diff(rpeaks) / fs
    valid = (rr >= min_rr) & (rr <= max_rr)
    return rr, valid


def reference_beats(ann):
    """Sample indices and symbols of the annotated beats (non-beat annotations dropped)."""
    symbols = np.asarray(ann.symbol)
    mask = np.isin(symbols, list(AAMI_MAP))
    return np.asarray(ann.sample)[mask], symbols[mask]


def match_peaks(detected, reference, tol):
    """For each detected peak, the index of the nearest reference beat within
    ``tol`` samples, or -1 if there is none."""
    detected = np.asarray(detected)
    reference = np.asarray(reference)
    if len(reference) == 0:
        return np.full(len(detected), -1)
    idx = np.searchsorted(reference, detected)
    left = np.clip(idx - 1, 0, len(reference) - 1)
    right = np.clip(idx, 0, len(reference) - 1)
    d_left = np.abs(detected - reference[left])
    d_right = np.abs(reference[right] - detected)
    nearest = np.where(d_left <= d_right, left, right)
    nearest[np.minimum(d_left, d_right) > tol] = -1
    return nearest


def evaluate_detection(detected, ann, fs, tol_s=0.15):
    """Sensitivity and positive predictivity of the detector against the
    reference annotations (150 ms tolerance, as in ANSI/AAMI EC57)."""
    ref, _ = reference_beats(ann)
    match = match_peaks(detected, ref, int(round(tol_s * fs)))
    tp = len(np.unique(match[match >= 0]))
    fp = len(detected) - tp
    fn = len(ref) - tp
    return {
        "reference_beats": int(len(ref)),
        "detected_beats": int(len(detected)),
        "tp": int(tp), "fp": int(fp), "fn": int(fn),
        "sensitivity": tp / max(tp + fn, 1),
        "ppv": tp / max(tp + fp, 1),
    }
