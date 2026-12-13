#!/usr/bin/env python
"""Can a multi-rate pacing protocol separate I_Ks from late I_Na?

The single-rate analysis (run_cell_identifiability.py, 1 Hz) leaves I_Ks and
late I_Na as the most collinear pair, gamma 7.49 in men and 9.33 in women.
Mechanistically they oppose each other over the plateau: late I_Na is inward
and lengthens the AP, I_Ks is outward and shortens it, so a rise in one and a
fall in the other move the AP almost identically.

They should not, however, respond alike to RATE. I_Ks deactivates slowly and
accumulates beat to beat as the diastolic interval shortens; late I_Na has no
comparable accumulation and weighs relatively more at long cycle lengths. If
that is true, observing the AP at several rates at once should rotate the two
sensitivity vectors apart and lower gamma.

This script builds the sensitivity matrix at each of several cycle lengths and
for the four rates stacked into one feature vector, and reports gamma for the
pair, for every pair, and the conditioning.

Two confounds are controlled:
  * gamma uses unit-norm columns, so it is invariant to the amount of data.
    Stacking four copies of the SAME rate leaves it unchanged; any fall under
    multi-rate stacking is rotation, not sample count. (Verified below.)
  * a fast rate forces a shorter observation window. The window controls rerun
    1000 ms truncated to each window used, so window and rate are separable.
"""
import argparse
import itertools
import json
import time

import myokit
import numpy as np

from chanmap.cellmodel import apply_factors
from chanmap.cellmodel import base_values, load_ord, qnames
from chanmap.config import OUTPUT_DIR
from chanmap.identifiability import analyse, collinearity_index, sensitivity_matrix
from chanmap.single_cell import apd, protocol, steady_state
from chanmap.tables import LAYERS, SEXES, layer_factors

PARAMS = ["INaL", "Ito", "ICaL", "IpCa", "IKr", "IKs", "IK1", "INaCa", "INaK", "IKb",
          "Jrel", "Jup", "CMDN"]
PAIR = ("IKs", "INaL")
STIM_AT = 20.0


def window_ms(cl):
    """Longest 2 ms-sampled window after the stimulus that stays inside one beat."""
    return float(min(600.0, cl - 50.0))


def alternans_check(model, base, sex, cl, prepace, n_beats=8, tol_ms=2.0):
    """Per-beat APD90 after pre-pacing, for every layer.

    The feature vector is ONE logged beat. Under alternans the beat that gets
    logged depends on the phase the run happens to land on, so a perturbation
    that flips the phase fabricates an APD change of the alternans amplitude -
    which is not a sensitivity. At cl=350 ms the male mid cell alternates by
    12.1 ms, enough to dominate the sensitivity columns entirely, so any rate
    that alternates must be rejected rather than analysed.
    """
    worst = {}
    for layer in LAYERS:
        m = apply_factors(model.clone(), layer_factors(sex, layer), base)
        sim = myokit.Simulation(m, protocol(cl))
        sim.pre(prepace * cl)
        tq, vq, _ = qnames(m)
        log = sim.run(n_beats * cl, log=[tq, vq], log_interval=0.1)
        t = np.asarray(log[tq]); v = np.asarray(log[vq]); t = t - t[0]
        a = []
        for k in range(n_beats):
            sel = (t >= k * cl) & (t < (k + 1) * cl)
            a.append(apd(t[sel] - k * cl, v[sel], 0.9))
        a = np.asarray(a)
        if not np.isfinite(a).all():
            worst[layer] = {"alternans_ms": float("inf"), "capture": False,
                            "apd90_ms": [None if not np.isfinite(x) else float(x) for x in a]}
            continue
        alt = float(abs(np.mean(a[0::2]) - np.mean(a[1::2])))
        worst[layer] = {"alternans_ms": alt, "capture": True,
                        "mean_apd90_ms": float(np.mean(a)),
                        "diastolic_interval_ms": float(cl - np.mean(a)),
                        "range_ms": float(np.nanmax(a) - np.nanmin(a)),
                        "apd90_ms": [float(x) for x in a]}
    bad = [l for l, w in worst.items()
           if not w["capture"] or w["alternans_ms"] > tol_ms]
    return worst, bad


def trace(model, base, sex, override, cl, prepace):
    """Concatenated endo/mid/epi AP on a 0-600 ms, 2 ms grid (NaN past the window)."""
    grid = np.arange(0.0, 600.0, 2.0)
    parts = []
    for layer in LAYERS:
        f = layer_factors(sex, layer)
        for k, v in override.items():
            f[k] = f.get(k, 1.0) * v
        _, t, v, _ = steady_state(model, f, cl=cl, n_beats=prepace, base=base)
        y = np.interp(grid, t - STIM_AT, v, left=np.nan, right=np.nan)
        y[grid > window_ms(cl)] = np.nan
        parts.append(y)
    return np.concatenate(parts)


def truncate(y, ms):
    """Keep only samples at or before ``ms`` in each of the three layer blocks."""
    grid = np.arange(0.0, 600.0, 2.0)
    keep = np.tile(grid <= ms, 3)
    return y[keep]


def gamma_table(S, names):
    g = {}
    for a, b in itertools.combinations(range(len(names)), 2):
        g[f"{names[a]}|{names[b]}"] = collinearity_index(S, [a, b])
    return g


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cls", nargs="+", type=float, default=[2000.0, 1000.0, 600.0, 400.0])
    p.add_argument("--step", type=float, default=0.1)
    p.add_argument("--noise-mv", type=float, default=1.0)
    p.add_argument("--prepace", type=int, default=300)
    p.add_argument("--sexes", nargs="+", choices=SEXES, default=list(SEXES))
    p.add_argument("--tag", default="", help="suffix for the output directory, so a second "
                   "run with different rates does not overwrite the first")
    p.add_argument("--alternans-tol", type=float, default=2.0,
                   help="reject a cycle length whose APD90 alternates by more than this (ms)")
    args = p.parse_args()

    out = OUTPUT_DIR / ("multirate" + (f"_{args.tag}" if args.tag else ""))
    out.mkdir(parents=True, exist_ok=True)
    model = load_ord()
    base = base_values(model)
    ia, ib = PARAMS.index(PAIR[0]), PARAMS.index(PAIR[1])
    report = {"cls": args.cls, "step": args.step, "noise_mv": args.noise_mv,
              "prepace": args.prepace, "pair": list(PAIR), "sexes": {}}

    for sex in args.sexes:
        raw = {}
        rejected = []
        for cl in args.cls:
            det, bad = alternans_check(model, base, sex, cl, args.prepace,
                                       tol_ms=args.alternans_tol)
            report.setdefault("alternans", {}).setdefault(sex, {})[str(int(cl))] = det
            if bad:
                worst = max(det[l]["alternans_ms"] for l in bad)
                print(f"  {sex} cl={cl:.0f}: REJECTED - alternans {worst:.1f} ms "
                      f"in {', '.join(bad)} (tolerance {args.alternans_tol} ms). "
                      f"One logged beat cannot represent an alternating AP.", flush=True)
                rejected.append(cl)
                continue
            t0 = time.time()
            y0 = trace(model, base, sex, {}, cl, args.prepace)
            ys = [trace(model, base, sex, {n: 1 + args.step}, cl, args.prepace) for n in PARAMS]
            raw[cl] = (y0, ys)
            print(f"  {sex} cl={cl:.0f} window {window_ms(cl):.0f} ms "
                  f"({time.time() - t0:.0f} s)", flush=True)

        entry = {"single_rate": {}, "window_controls": {}}

        # one rate at a time, each on its own (longest in-beat) window
        for cl in [c for c in args.cls if c in raw]:
            y0, ys = raw[cl]
            w = window_ms(cl)
            S = sensitivity_matrix(truncate(y0, w), [truncate(y, w) for y in ys], args.step)
            res = analyse(S, PARAMS, noise_sd=args.noise_mv)
            entry["single_rate"][str(int(cl))] = {
                "window_ms": w, "n_samples": int(S.shape[0]),
                "gamma_pair": collinearity_index(S, [ia, ib]),
                "condition_number": res["condition_number"],
                "crlb": {n: res["params"][n]["crlb_sd_log"] for n in PARAMS},
                "worst_pairs": sorted(gamma_table(S, PARAMS).items(),
                                      key=lambda kv: -kv[1])[:5],
            }

        # window controls: 1000 ms re-analysed on each window the fast rates force
        if 1000.0 in raw:
            y0, ys = raw[1000.0]
            for cl in [c for c in args.cls if c in raw]:
                w = window_ms(cl)
                S = sensitivity_matrix(truncate(y0, w), [truncate(y, w) for y in ys], args.step)
                entry["window_controls"][f"1000ms_window_{int(w)}"] = {
                    "window_ms": w, "gamma_pair": collinearity_index(S, [ia, ib]),
                    "condition_number": analyse(S, PARAMS, noise_sd=args.noise_mv)["condition_number"],
                }

        # all rates stacked into one feature vector
        accepted = [c for c in args.cls if c in raw]
        entry["accepted_cls"] = accepted
        entry["rejected_cls"] = rejected
        y0s, yss = [], [[] for _ in PARAMS]
        for cl in accepted:
            y0, ys = raw[cl]
            w = window_ms(cl)
            y0s.append(truncate(y0, w))
            for j, y in enumerate(ys):
                yss[j].append(truncate(y, w))
        Sm = sensitivity_matrix(np.concatenate(y0s),
                                [np.concatenate(v) for v in yss], args.step)
        res = analyse(Sm, PARAMS, noise_sd=args.noise_mv)
        entry["stacked"] = {
            "n_samples": int(Sm.shape[0]),
            "gamma_pair": collinearity_index(Sm, [ia, ib]),
            "condition_number": res["condition_number"],
            "crlb": {n: res["params"][n]["crlb_sd_log"] for n in PARAMS},
            "worst_pairs": sorted(gamma_table(Sm, PARAMS).items(), key=lambda kv: -kv[1])[:5],
        }

        # sample-count control: the SAME rate stacked four times.
        y0, ys = raw[1000.0] if 1000.0 in raw else raw[args.cls[0]]
        w = window_ms(1000.0 if 1000.0 in raw else args.cls[0])
        k = len(accepted)
        Sr = sensitivity_matrix(np.concatenate([truncate(y0, w)] * k),
                                [np.concatenate([truncate(y, w)] * k) for y in ys], args.step)
        rres = analyse(Sr, PARAMS, noise_sd=args.noise_mv)
        entry["repeat_control"] = {
            "n_samples": int(Sr.shape[0]),
            "gamma_pair": collinearity_index(Sr, [ia, ib]),
            "condition_number": rres["condition_number"],
            "crlb_pair": {n: rres["params"][n]["crlb_sd_log"] for n in PAIR},
        }

        # angle between the two sensitivity vectors, per rate and stacked
        def angle(S):
            a, b = S[:, ia], S[:, ib]
            c = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
            return float(np.degrees(np.arccos(np.clip(c, -1, 1))))
        entry["angle_deg"] = {str(int(cl)): angle(sensitivity_matrix(
            truncate(raw[cl][0], window_ms(cl)),
            [truncate(y, window_ms(cl)) for y in raw[cl][1]], args.step)) for cl in accepted}
        entry["angle_deg"]["stacked"] = angle(Sm)

        report["sexes"][sex] = entry
        np.save(out / f"S_stacked_{sex}.npy", Sm)
        print(f"{sex}: gamma({PAIR[0]},{PAIR[1]}) stacked {entry['stacked']['gamma_pair']:.2f} "
              f"vs 1 Hz {entry['single_rate']['1000']['gamma_pair']:.2f}", flush=True)

    (out / "multirate.json").write_text(json.dumps(report, indent=2))
    print(f"\nwritten {out / 'multirate.json'}")
