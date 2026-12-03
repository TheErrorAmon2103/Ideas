"""Biomarkers from a strand simulation: pseudo-ECG intervals and tissue-level
activation / repolarisation measures."""
import numpy as np


def tissue_markers(t, v, x, act_thresh=-40.0, rep_frac=0.9):
    """Activation time, repolarisation time (90%) and APD per cell, plus the
    transmural conduction velocity and dispersion of repolarisation."""
    n = v.shape[1]
    act = np.full(n, np.nan)
    rep = np.full(n, np.nan)
    for i in range(n):
        above = np.flatnonzero(v[:, i] > act_thresh)
        if not len(above):
            continue
        act[i] = t[above[0]]
        vmin, vmax = v[0, i], v[above[0]:, i].max()
        thresh = vmax - rep_frac * (vmax - vmin)
        k = np.argmax(v[:, i])
        below = np.flatnonzero(v[k:, i] < thresh)
        if len(below):
            rep[i] = t[k + below[0]]
    inner = slice(int(0.1 * n), int(0.9 * n))
    dx = x[inner][-1] - x[inner][0]
    cv = dx / (act[inner][-1] - act[inner][0]) * 1000.0 if np.isfinite(act[inner][[0, -1]]).all() else np.nan
    return {"activation_ms": act, "repolarisation_ms": rep, "apd90_ms": rep - act,
            "total_activation_ms": float(np.nanmax(act) - np.nanmin(act)),
            "cv_cm_per_s": float(cv),
            "tdr_ms": float(np.nanmax(rep) - np.nanmin(rep))}


def ecg_markers(t, ecg, rep_times):
    """T-wave measures from a pseudo-ECG, using the tissue's repolarisation
    times to place the T-wave window (so ST-segment slopes are not mistaken
    for the T wave).

    Baseline: median of the last 50 ms. T window: from 60 ms before the
    earliest to 40 ms after the latest cell repolarisation. T peak: largest
    deflection in that window (signed). T end: tangent method on the
    terminal limb, intersected with the baseline. QT is from the stimulus.
    Also returns the T-wave area (signed integral over the window), which is
    robust when the T wave is small or biphasic.
    """
    base = float(np.median(ecg[t > t.max() - 50]))
    y = ecg - base
    lo, hi = np.nanmin(rep_times) - 60.0, min(np.nanmax(rep_times) + 40.0, t.max())
    win = (t >= lo) & (t <= hi)
    tw, yw = t[win], y[win]
    k = int(np.argmax(np.abs(yw)))
    sign = np.sign(yw[k]) or 1.0
    t_peak, amp = float(tw[k]), float(yw[k])
    slope = np.gradient(yw, tw)
    j = k + int(np.argmax(-sign * slope[k:]))
    t_end = float(tw[j] - yw[j] / slope[j]) if slope[j] != 0 else float("nan")
    return {"t_peak_ms": t_peak, "t_amp": amp, "t_end_ms": t_end, "qt_ms": t_end, "tpe_ms": t_end - t_peak,
            "t_area": float(np.trapezoid(yw, tw)), "qt_tissue_ms": float(np.nanmax(rep_times))}


def all_markers(result):
    tm = tissue_markers(result["t"], result["v"], result["x"])
    em = ecg_markers(result["t"], result["ecg"], tm["repolarisation_ms"])
    out = {k: v for k, v in tm.items() if not isinstance(v, np.ndarray)}
    for layer in ("endo", "mid", "epi"):
        out[f"apd90_{layer}_ms"] = float(np.nanmean(tm["apd90_ms"][result["layers"] == layer]))
    out.update(em)
    return out
