"""1D transmural strand (endo -> mid -> epi) and its pseudo-ECG.

Layout follows Gima & Rudy 2002 (Circ Res 90:889): a 1.65 cm strand of 165
cells, 0.01 cm apart, with the first 60 cells endocardial, the next 45 mid-
myocardial and the last 60 epicardial; it is stimulated at the endocardial end
and the "ECG" is the extracellular potential at an electrode on the strand axis
2 cm beyond the epicardial end. Sex enters through the per-layer conductance
factors, the diffusivity and the strand length (see ``tables``).
"""
import os

import numpy as np
import myokit

from .cellmodel import TARGETS, base_values, qnames
from .single_cell import protocol, steady_state
from .tables import DIFFUSIVITY, LAYERS, SIZE_SCALE, layer_factors

LAYER_FRACTIONS = {"endo": 60 / 165, "mid": 45 / 165, "epi": 60 / 165}
DX_CM = 0.01
MALE_LENGTH_CM = 1.65
ELECTRODE_OFFSET_CM = 2.0


def layer_map(n_cells):
    """Layer name for each cell index (endo first)."""
    n_endo = int(round(LAYER_FRACTIONS["endo"] * n_cells))
    n_mid = int(round(LAYER_FRACTIONS["mid"] * n_cells))
    return np.array(["endo"] * n_endo + ["mid"] * n_mid + ["epi"] * (n_cells - n_endo - n_mid))


def strand_factors(sex, overrides=None, layer_overrides=None):
    """{layer: {current: factor}} = Peirlinck sex x layer factors, times global
    ``overrides`` (e.g. a channelopathy or sampled conductance scalings), times
    optional per-layer ``layer_overrides`` {layer: {current: factor}}."""
    out = {}
    for layer in LAYERS:
        f = layer_factors(sex, layer)
        for src in (overrides or {}, (layer_overrides or {}).get(layer, {})):
            for k, v in src.items():
                f[k] = f.get(k, 1.0) * v
        out[layer] = f
    return out


def pseudo_ecg(v, x_cm, diffusivity, electrode_cm):
    """Unipolar pseudo-ECG (Gima & Rudy 2002):
        phi(t) = D * integral( -dV/dx * d(1/r)/dx ) dx,  r = electrode - x.
    ``v`` is (n_time, n_cells). Units are arbitrary but consistent across runs."""
    dvdx = np.gradient(v, x_cm, axis=1)
    r = electrode_cm - x_cm
    d_inv_r = 1.0 / r ** 2               # d(1/r)/dx for r = electrode - x
    return diffusivity * np.trapezoid(-dvdx * d_inv_r, x_cm, axis=1)


def simulate_strand(model, sex, overrides=None, layer_overrides=None, cl=1000.0, prepace_beats=300,
                    tissue_beats=2, dt=0.001, log_interval=1.0, diffusivity=None, length_cm=None,
                    stim_cells=5, stim_duration=1.0, threads=None, dx=DX_CM, record_ms=None):
    """Pre-pace one cell per layer, load those states into the strand, run
    ``tissue_beats`` beats and return the last one.

    Returns a dict with t (ms from the stimulus), x (cm), layers, v (time x
    cells), ecg, and the settings used.

    Step size: myokit's tissue solvers use forward Euler. With dt >= 0.0025 ms
    ORd's subspace calcium (cass) runs away to millimolar levels in cells that
    are excited by their neighbours rather than by the stimulus, and mid-wall
    cells never repolarise (also with Rush-Larsen, and also in
    myokit.Simulation1d). At dt = 0.001 ms a propagated mid cell reproduces the
    single-cell (CVODES) APD90 exactly, so that is the default.

    ``dx`` (cm) sets the cell spacing (0.01 cm reference; 0.02 cm halves the
    cost) and ``record_ms`` how much of the last beat is simulated and logged
    (default: the full cycle).
    """
    if threads is not None:
        os.environ["POCL_MAX_PTHREAD_COUNT"] = str(threads)
    diffusivity = DIFFUSIVITY[sex] if diffusivity is None else diffusivity
    length_cm = MALE_LENGTH_CM * SIZE_SCALE[sex] if length_cm is None else length_cm
    n = int(round(length_cm / dx))
    layers = layer_map(n)
    x = np.arange(n) * dx
    base = base_values(model)
    factors = strand_factors(sex, overrides, layer_overrides)

    states = {}
    for layer in LAYERS:
        states[layer], *_ = steady_state(model, factors[layer], cl=cl, n_beats=prepace_beats, base=base)

    stim_offset = 20.0
    sim = myokit.SimulationOpenCL(model, protocol(cl, stim_duration, stim_offset), ncells=n,
                                  precision=myokit.DOUBLE_PRECISION, rl=False)
    sim.set_step_size(dt)
    sim.set_conductance(diffusivity / dx ** 2)
    sim.set_paced_cells(stim_cells)
    for k, q in TARGETS.items():
        vals = np.array([base[k] * factors[layer].get(k, 1.0) for layer in layers])
        if np.ptp(vals) > 0:
            sim.set_field(q, vals)
        else:
            sim.set_constant(q, float(vals[0]))
    for i, layer in enumerate(layers):
        sim.set_state(states[layer], x=i)

    if tissue_beats > 1:
        sim.run((tissue_beats - 1) * cl, log=myokit.LOG_NONE, progress=None)
    tq, vq, _ = qnames(model)
    log = sim.run(record_ms or cl, log=[tq, vq], log_interval=log_interval, progress=None, report_nan=False)
    t = np.asarray(log[tq])
    t = t - t[0] - stim_offset
    v = np.stack([np.asarray(log[f"{i}.{vq}"]) for i in range(n)], axis=1)
    ecg = pseudo_ecg(v, x, diffusivity, x[-1] + ELECTRODE_OFFSET_CM)
    return {"t": t, "x": x, "layers": layers, "v": v, "ecg": ecg, "sex": sex,
            "diffusivity": diffusivity, "length_cm": length_cm, "cl": cl,
            "overrides": overrides or {}, "layer_overrides": layer_overrides or {}}
