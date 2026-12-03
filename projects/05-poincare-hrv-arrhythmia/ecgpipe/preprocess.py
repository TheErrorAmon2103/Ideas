"""Signal cleaning: baseline-wander removal, powerline notch and band-pass filtering."""
import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import butter, filtfilt, iirnotch, sosfiltfilt


def _odd(n: int) -> int:
    return n if n % 2 else n + 1


def remove_baseline(signal, fs):
    """Estimate baseline wander with a 200 ms then 600 ms median filter and subtract it."""
    baseline = median_filter(signal, size=_odd(int(0.2 * fs)), mode="nearest")
    baseline = median_filter(baseline, size=_odd(int(0.6 * fs)), mode="nearest")
    return signal - baseline


def clean_ecg(signal, fs, lowcut=0.5, highcut=40.0, notch_hz=60.0, order=4):
    """Return a cleaned copy of a single-lead ECG.

    Steps: fill NaNs -> median-filter baseline removal -> notch at the mains
    frequency (60 Hz for MIT-BIH, use 50 Hz for European recordings, 0 to skip)
    -> zero-phase Butterworth band-pass.
    """
    x = np.asarray(signal, dtype=np.float64).copy()
    nans = np.isnan(x)
    if nans.any():
        x[nans] = np.interp(np.flatnonzero(nans), np.flatnonzero(~nans), x[~nans])

    x = remove_baseline(x, fs)

    if notch_hz and notch_hz < fs / 2:
        b, a = iirnotch(notch_hz, Q=30.0, fs=fs)
        x = filtfilt(b, a, x)

    highcut = min(highcut, 0.45 * fs)
    sos = butter(order, [lowcut, highcut], btype="bandpass", fs=fs, output="sos")
    return sosfiltfilt(sos, x)
