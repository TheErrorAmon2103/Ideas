#!/usr/bin/env python
"""Pairwise identifiability of the three long-QT subtype currents.

LQT1 (I_Ks), LQT2 (I_Kr) and LQT3 (late I_Na) are managed differently, so telling
them apart matters clinically. This asks a narrower question than "can you classify
the subtype": can the MAGNITUDE of each of these conductances be recovered
separately, or do pairs of them move the waveform in nearly parallel ways?

Brun et al. 2001 collinearity index; gamma > ~10-15 means a subset is practically
non-identifiable. Reads the sensitivity matrices already written by
run_cell_identifiability.py -- no simulation.
"""
import itertools
from pathlib import Path

import numpy as np

from chanmap.identifiability import collinearity_index

ROOT = Path(__file__).resolve().parent
PARAMS = ["INaL", "Ito", "ICaL", "IpCa", "IKr", "IKs", "IK1", "INaCa", "INaK", "IKb",
          "Jrel", "Jup", "CMDN"]
SUBTYPE = {"LQT1": "IKs", "LQT2": "IKr", "LQT3": "INaL"}

for sex in ("male", "female"):
    S = np.load(ROOT / "outputs" / "cell_identifiability" / f"S_{sex}.npy")
    idx = {p: i for i, p in enumerate(PARAMS)}
    print(f"== {sex}")
    for a, b in itertools.combinations(SUBTYPE, 2):
        g = collinearity_index(S, [idx[SUBTYPE[a]], idx[SUBTYPE[b]]])
        print(f"   {a} ({SUBTYPE[a]:4s}) vs {b} ({SUBTYPE[b]:4s}):  gamma = {g:5.2f}")
