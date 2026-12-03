"""Local identifiability of conductances from the pseudo-ECG.

For a baseline (one sex) we perturb each conductance by a small relative step
and record how the ECG changes. With features y and log-parameters theta,

    S[:, j] = d y / d log(theta_j)        (finite differences)

Under additive Gaussian measurement noise (SD sigma), the Fisher information is
S^T S / sigma^2. Its singular values tell how many parameter combinations the
ECG pins down; near-zero singular values are combinations the ECG cannot see.
Per-parameter summaries:
  - sensitivity norm ||S[:, j]||          how much the ECG moves at all,
  - collinearity index of Brun et al. 2001 (Water Resour Res 37:1015) for subsets,
    gamma = 1 / sqrt(min eig(S_n^T S_n)) with unit-norm columns S_n; gamma > ~10-15
    means the subset is practically non-identifiable (compensating parameters),
  - Cramer-Rao lower bound on the SD of log(theta_j) for a given noise level.
"""
import itertools

import numpy as np


def ecg_feature_vector(t, ecg, t_max=600.0, step=2.0, qrs_end=None):
    """The ST-T part of the pseudo-ECG resampled on a fixed grid (the QRS is
    excluded because conduction is not among the inferred parameters here)."""
    start = (qrs_end or 0.0) + 20.0
    grid = np.arange(start, t_max, step)
    base = np.median(ecg[t > t.max() - 50])
    return grid, np.interp(grid, t, ecg - base)


def sensitivity_matrix(y0, y_plus, rel_step):
    """S[:, j] = (y_plus[j] - y0) / log(1 + rel_step)."""
    return np.stack([(yp - y0) / np.log1p(rel_step) for yp in y_plus], axis=1)


def collinearity_index(S, cols):
    Sn = S[:, cols] / np.linalg.norm(S[:, cols], axis=0, keepdims=True)
    lam = np.linalg.eigvalsh(Sn.T @ Sn)
    return float(1.0 / np.sqrt(max(lam[0], 1e-300)))


def analyse(S, names, noise_sd, max_subset=3):
    """Singular values, per-parameter sensitivity / Cramer-Rao bound and the
    worst collinearity indices among subsets of up to ``max_subset`` parameters."""
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    fim = S.T @ S / noise_sd ** 2
    cov = np.linalg.pinv(fim)
    norms = np.linalg.norm(S, axis=0)
    out = {
        "singular_values": sv.tolist(),
        "condition_number": float(sv[0] / sv[-1]) if sv[-1] > 0 else float("inf"),
        "right_singular_vectors": {f"v{i}": dict(zip(names, Vt[i].round(4).tolist())) for i in range(len(sv))},
        "params": {n: {"sensitivity_norm": float(norms[j]),
                       "crlb_sd_log": float(np.sqrt(max(cov[j, j], 0.0))),
                       "crlb_sd_log_alone": float(noise_sd / norms[j]) if norms[j] > 0 else float("inf")}
                   for j, n in enumerate(names)},
    }
    active = [j for j in range(len(names)) if norms[j] > 1e-12]
    worst = []
    for k in range(2, max_subset + 1):
        for cols in itertools.combinations(active, k):
            worst.append((collinearity_index(S, list(cols)), [names[c] for c in cols]))
    worst.sort(reverse=True)
    out["most_collinear_subsets"] = [{"gamma": g, "params": p} for g, p in worst[:15]]
    return out
