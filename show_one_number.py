#!/usr/bin/env python
"""Compute one number -- gamma = 7.49 -- from scratch, printing every stage.

This exists to be run in front of someone. It takes the published O'Hara-Rudy
model, perturbs two conductances, and arrives at the collinearity index quoted in
the abstract, showing each intermediate quantity on the way. Nothing is read from
a results file; every number below is computed in this process.

    .venv/bin/python show_one_number.py            # men,   expect 7.49
    .venv/bin/python show_one_number.py --sex female   # women, expect 9.33

Takes about a minute.
"""
import argparse
import numpy as np

from chanmap.cellmodel import base_values, load_ord
from chanmap.identifiability import collinearity_index, sensitivity_matrix
from chanmap.single_cell import steady_state
from chanmap.tables import LAYERS, layer_factors

GRID = np.arange(0.0, 600.0, 2.0)          # 300 samples per layer, 0-600 ms at 500 Hz
PAIR = ["IKs", "INaL"]                      # LQT1 and LQT3
STEP = 0.10                                 # perturb each conductance by 10%


def beat(model, base, sex, override, cl, prepace):
    """One 900-sample feature vector: the steady-state AP of all three layers."""
    parts = []
    for layer in LAYERS:
        factors = layer_factors(sex, layer)          # Peirlinck sex x layer scaling
        for name, mult in override.items():
            factors[name] = factors.get(name, 1.0) * mult
        _, t, v, _ = steady_state(model, factors, cl=cl, n_beats=prepace, base=base)
        parts.append(np.interp(GRID, t - 20.0, v))   # stimulus is at t = 20 ms
    return np.concatenate(parts)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sex", choices=("male", "female"), default="male")
    ap.add_argument("--cl", type=float, default=1000.0, help="cycle length in ms (1000 = 60 bpm)")
    ap.add_argument("--prepace", type=int, default=300, help="beats paced before measuring")
    a = ap.parse_args()

    print(f"\nSTEP 1  Load the published O'Hara-Rudy 2011 human ventricular cell model.")
    model = load_ord()
    base = base_values(model)
    print(f"        Endocardial baseline: g_Ks = {base['IKs']} , g_NaL = {base['INaL']}")
    print(f"        These are the paper's values, not ours. Nothing typed in by hand.\n")

    print(f"STEP 2  Build the {a.sex} heart: multiply each conductance by the Peirlinck")
    print(f"        sex x wall-layer factor, then pace {a.prepace} beats at {a.cl:.0f} ms to steady state.")
    for layer in LAYERS:
        f = layer_factors(a.sex, layer)
        print(f"          {layer:4s}  I_Ks x {f['IKs']:.2f}   late I_Na x {f['INaL']:.2f}")

    y0 = beat(model, base, a.sex, {}, a.cl, a.prepace)
    print(f"        Feature vector: {y0.size} samples "
          f"({len(LAYERS)} layers x {GRID.size}), range {y0.min():.1f} to {y0.max():.1f} mV\n")

    print(f"STEP 3  Raise each conductance by {STEP:.0%}, one at a time, and re-pace.")
    ys = []
    for name in PAIR:
        y = beat(model, base, a.sex, {name: 1 + STEP}, a.cl, a.prepace)
        ys.append(y)
        print(f"          {name:5s} +{STEP:.0%}  ->  the beat moves by at most "
              f"{np.abs(y - y0).max():.3f} mV")

    print(f"\nSTEP 4  Sensitivity matrix S: column j is how the beat moves per unit")
    print(f"        change in log(conductance j).  S = (y_perturbed - y_baseline) / log(1.1)")
    S = sensitivity_matrix(y0, ys, STEP)
    print(f"        S has shape {S.shape}  ({S.shape[0]} samples x {S.shape[1]} parameters)")
    for j, name in enumerate(PAIR):
        print(f"          |S[:,{j}]|  {name:5s} = {np.linalg.norm(S[:, j]):8.2f}")

    print(f"\nSTEP 5  Do the two columns point in the same direction? If they do, the two")
    print(f"        channels change the beat the same way and cannot be told apart.")
    u = S[:, 0] / np.linalg.norm(S[:, 0])
    w = S[:, 1] / np.linalg.norm(S[:, 1])
    cos = float(u @ w)
    print(f"          cosine of the angle between them = {cos:+.6f}")
    print(f"          angle = {np.degrees(np.arccos(cos)):.2f} degrees   (180 = exact opposites)")

    print(f"\nSTEP 6  Collinearity index (Brun et al. 2001): gamma = 1/sqrt(smallest")
    print(f"        eigenvalue of S_n^T S_n), with the columns scaled to unit length.")
    Sn = np.stack([u, w], axis=1)
    lam = np.linalg.eigvalsh(Sn.T @ Sn)
    print(f"          eigenvalues = {lam[0]:.6f}, {lam[1]:.6f}")
    print(f"          gamma = 1/sqrt({lam[0]:.6f}) = {1/np.sqrt(lam[0]):.4f}")

    g = collinearity_index(S, [0, 1])
    print(f"\n==> gamma for I_Ks and late I_Na ({a.sex}, {a.cl:.0f} ms) = {g:.2f}")
    print(f"    Above roughly 10-15 means the pair is practically non-identifiable.")
    print(f"    I_Ks is LQT1. Late I_Na is LQT3.\n")
