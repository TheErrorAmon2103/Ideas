#!/usr/bin/env python
"""Does a mexiletine challenge separate I_Ks from late I_Na?

At one rate the pair is the most collinear in the model (gamma 7.49 men, 9.33
women) because late I_Na is inward over the plateau and I_Ks outward over the
same window, so a rise in one looks like a fall in the other.

Mexiletine blocks late I_Na. Recording the AP twice - once at baseline, once
under block - and treating the PAIR of recordings as one observation should
rotate the two sensitivity columns apart: under block the AP depends much less
on late I_Na than it does on I_Ks, so the ratio of the two sensitivities is not
what it was at baseline. This is already how LQT3 is approached clinically.

Arms (all at one cycle length, steady state):
  baseline            the published single-rate case
  drug                under block, on its own
  baseline+drug       the challenge: both recordings as one feature vector
  baseline x2         sample-count control. gamma normalises the columns, so
                      stacking the same recording twice cannot change it; this
                      is printed to show that, making any fall under
                      baseline+drug a rotation rather than more data.

IMPORTANT CAVEAT. Mexiletine is modelled here as a pure fractional reduction of
g_NaL. The real drug is not pure: it blocks peak I_Na use-dependently and has
some I_Kr block, and its late-I_Na block is itself use-dependent rather than a
fixed fraction. A pure block is therefore the idealised best case, and any
improvement reported here is an UPPER BOUND on what the challenge can buy, in
the same sense as the Cramer-Rao bounds themselves.
"""
import argparse
import itertools
import json
import time

import numpy as np

from chanmap.cellmodel import base_values, load_ord
from chanmap.config import OUTPUT_DIR
from chanmap.identifiability import analyse, collinearity_index, sensitivity_matrix
from chanmap.single_cell import steady_state
from chanmap.tables import LAYERS, SEXES, layer_factors

PARAMS = ["INaL", "Ito", "ICaL", "IpCa", "IKr", "IKs", "IK1", "INaCa", "INaK", "IKb",
          "Jrel", "Jup", "CMDN"]
PAIR = ("IKs", "INaL")
TARGET = "INaL"
STIM_AT = 20.0
GRID = np.arange(0.0, 600.0, 2.0)


def trace(model, base, sex, override, cl, prepace):
    parts = []
    for layer in LAYERS:
        f = layer_factors(sex, layer)
        for k, v in override.items():
            f[k] = f.get(k, 1.0) * v
        _, t, v, _ = steady_state(model, f, cl=cl, n_beats=prepace, base=base)
        parts.append(np.interp(GRID, t - STIM_AT, v))
    return np.concatenate(parts)


def arm(model, base, sex, remaining, args):
    """Baseline (remaining=1.0) or drug arm: g_NaL scaled by ``remaining``.

    The perturbation is on the underlying conductance, so under block the
    effective scaling for the I_NaL column is remaining*(1+step).
    """
    y0 = trace(model, base, sex, {TARGET: remaining} if remaining != 1.0 else {}, cl=args.cl,
               prepace=args.prepace)
    ys = []
    for n in PARAMS:
        ov = {} if remaining == 1.0 else {TARGET: remaining}
        ov[n] = ov.get(n, 1.0) * (1 + args.step)
        ys.append(trace(model, base, sex, ov, cl=args.cl, prepace=args.prepace))
    return y0, ys


def summarise(y0, ys, names, step, noise, ia, ib):
    S = sensitivity_matrix(y0, ys, step)
    res = analyse(S, names, noise_sd=noise)
    a, b = S[:, ia], S[:, ib]
    cos = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
    pairs = {f"{names[i]}|{names[j]}": collinearity_index(S, [i, j])
             for i, j in itertools.combinations(range(len(names)), 2)}
    return {
        "n_samples": int(S.shape[0]),
        "gamma_pair": collinearity_index(S, [ia, ib]),
        "angle_deg": float(np.degrees(np.arccos(np.clip(cos, -1, 1)))),
        "condition_number": res["condition_number"],
        "crlb": {n: res["params"][n]["crlb_sd_log"] for n in names},
        "worst_pairs": sorted(pairs.items(), key=lambda kv: -kv[1])[:5],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--blocks", nargs="+", type=float, default=[0.3, 0.5, 0.7],
                   help="fraction of late I_Na blocked by the modelled drug")
    p.add_argument("--cl", type=float, default=1000.0)
    p.add_argument("--step", type=float, default=0.1)
    p.add_argument("--noise-mv", type=float, default=1.0)
    p.add_argument("--prepace", type=int, default=300)
    args = p.parse_args()

    out = OUTPUT_DIR / "drug_challenge"
    out.mkdir(parents=True, exist_ok=True)
    model = load_ord()
    base = base_values(model)
    ia, ib = PARAMS.index(PAIR[0]), PARAMS.index(PAIR[1])
    report = {"cl": args.cl, "step": args.step, "noise_mv": args.noise_mv,
              "prepace": args.prepace, "pair": list(PAIR), "target": TARGET,
              "blocks": args.blocks, "model": "g_NaL scaled; see docstring caveat",
              "sexes": {}}

    for sex in SEXES:
        t0 = time.time()
        b0, bs = arm(model, base, sex, 1.0, args)
        print(f"  {sex} baseline ({time.time() - t0:.0f} s)", flush=True)
        entry = {"baseline": summarise(b0, bs, PARAMS, args.step, args.noise_mv, ia, ib)}

        # sample-count control: the same recording stacked twice
        entry["baseline_x2"] = summarise(
            np.concatenate([b0, b0]), [np.concatenate([y, y]) for y in bs],
            PARAMS, args.step, args.noise_mv, ia, ib)

        entry["blocks"] = {}
        for frac in args.blocks:
            t1 = time.time()
            d0, ds = arm(model, base, sex, 1.0 - frac, args)
            print(f"  {sex} block {frac:.0%} ({time.time() - t1:.0f} s)", flush=True)
            entry["blocks"][f"{frac:.2f}"] = {
                "drug_alone": summarise(d0, ds, PARAMS, args.step, args.noise_mv, ia, ib),
                "baseline_plus_drug": summarise(
                    np.concatenate([b0, d0]),
                    [np.concatenate([y, z]) for y, z in zip(bs, ds)],
                    PARAMS, args.step, args.noise_mv, ia, ib),
            }
            g = entry["blocks"][f"{frac:.2f}"]["baseline_plus_drug"]["gamma_pair"]
            print(f"    -> gamma(IKs,INaL) baseline+drug {g:.2f} "
                  f"(baseline {entry['baseline']['gamma_pair']:.2f}, "
                  f"control {entry['baseline_x2']['gamma_pair']:.2f})", flush=True)

        report["sexes"][sex] = entry

    (out / "drug_challenge.json").write_text(json.dumps(report, indent=2))
    print(f"\nwritten {out / 'drug_challenge.json'}")
