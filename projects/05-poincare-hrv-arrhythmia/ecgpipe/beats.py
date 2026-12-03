"""Cut fixed-length heartbeat windows around detected R-peaks and label them."""
import numpy as np
from scipy.signal import resample

from .config import AAMI_CLASSES, AAMI_MAP
from .rpeaks import match_peaks, reference_beats

RR_FEATURE_NAMES = ["pre_rr", "post_rr", "local_rr", "pre_over_local"]


def beat_labels(rpeaks, ann, fs, tol_s=0.15):
    """AAMI class of the reference beat nearest to each detected peak (None if unmatched)."""
    ref_samples, ref_symbols = reference_beats(ann)
    match = match_peaks(rpeaks, ref_samples, int(round(tol_s * fs)))
    return [AAMI_MAP[ref_symbols[m]] if m >= 0 else None for m in match]


def rr_features(rpeaks, fs, local_window=10):
    """Per-beat RR context, normalised by the record's median RR so the values
    are comparable across patients with different resting heart rates."""
    rr = np.diff(rpeaks) / fs
    pre = np.concatenate([[np.nan], rr])
    post = np.concatenate([rr, [np.nan]])
    local = np.array([np.nanmean(pre[max(1, i - local_window + 1):i + 1]) if i > 0 else np.nan
                      for i in range(len(rpeaks))])
    med = np.median(rr)
    return np.stack([pre / med, post / med, local / med, pre / local], axis=1)


def rr_context(rpeaks, fs, n_context=32):
    """The RR sequence each beat's local Poincaré plot is drawn from.

    Row i holds the ``n_context`` intervals ending at beat i followed by the
    interval after it, divided by the record's median RR, so its last
    consecutive pair is beat i's own (pre-RR, post-RR) point. Intervals before
    the start or after the end of the record are NaN.
    """
    rr = np.diff(rpeaks) / fs
    rr = rr / np.median(rr)
    padded = np.concatenate([np.full(n_context, np.nan), rr, [np.nan]])
    return np.lib.stride_tricks.sliding_window_view(padded, n_context + 1)[:len(rpeaks)].copy()


def local_templates(segments, n_context=32):
    """Median of the previous ``n_context`` beat windows for each beat (the next ones
    for the first beats of a record). It is the patient's own recent "typical"
    beat, so the model can see how a beat differs from it; no labels are used."""
    out = np.empty_like(segments)
    for i in range(len(segments)):
        lo = max(0, i - n_context)
        ref = segments[lo:i] if i - lo >= 4 else segments[i + 1:i + 1 + n_context]
        out[i] = np.median(ref, axis=0) if len(ref) else segments[i]
    return out


def extract_beats(clean, fs, rpeaks, labels, pre_s=0.25, post_s=0.45, length=256, n_context=32,
                  keep_unlabelled=False):
    """Return (X, T, rr, ctx, y, peak_samples).

    X:   (n, 1, length) z-scored beat waveforms, resampled to ``length`` points so
         records with different sampling rates share one input size.
    T:   (n, 1, length) local template: median of the previous ``n_context`` beats.
    rr:  (n, 4) RR context features (see ``RR_FEATURE_NAMES``).
    ctx: (n, n_context + 1) normalised RR sequence for the beat's Poincaré image
         (see ``rr_context``).
    y:   (n,) integer index into ``AAMI_CLASSES``; -1 for unlabelled beats.
    Beats at the record edges or with an incomplete RR context are skipped, and
    so are beats without a reference label unless ``keep_unlabelled`` is set.
    Templates are built from every detected beat, labelled or not.
    """
    pre, post = int(round(pre_s * fs)), int(round(post_s * fs))
    feats = rr_features(rpeaks, fs)
    ctx_all = rr_context(rpeaks, fs, n_context)

    inside = np.flatnonzero((rpeaks - pre >= 0) & (rpeaks + post <= len(clean)))
    segs = np.empty((len(inside), length), np.float32)
    for j, i in enumerate(inside):
        seg = clean[rpeaks[i] - pre:rpeaks[i] + post]
        if len(seg) != length:
            seg = resample(seg, length)
        segs[j] = (seg - seg.mean()) / (seg.std() + 1e-8)
    templates = local_templates(segs, n_context)

    keep = [j for j, i in enumerate(inside)
            if (labels[i] is not None or keep_unlabelled) and np.all(np.isfinite(feats[i]))]
    if not keep:
        return (np.zeros((0, 1, length), np.float32), np.zeros((0, 1, length), np.float32),
                np.zeros((0, len(RR_FEATURE_NAMES)), np.float32), np.zeros((0, n_context + 1), np.float32),
                np.zeros(0, np.int64), np.zeros(0, np.int64))
    keep = np.array(keep)
    idx = inside[keep]
    y = np.array([AAMI_CLASSES.index(labels[i]) if labels[i] is not None else -1 for i in idx], np.int64)
    return (segs[keep][:, None, :], templates[keep][:, None, :], feats[idx].astype(np.float32),
            ctx_all[idx].astype(np.float32), y, rpeaks[idx].astype(np.int64))
