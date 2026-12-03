"""Single-cell pacing to steady state and action-potential biomarkers."""
import numpy as np
import myokit

from .cellmodel import apply_factors, base_values, qnames


def protocol(cl=1000.0, duration=0.5, offset=20.0):
    return myokit.pacing.blocktrain(period=cl, duration=duration, offset=offset)


def apd(t, v, frac=0.9):
    """APD at ``frac`` repolarisation of the first AP in (t, v): time from the
    maximum upstroke velocity to the crossing of v_rest + (1 - frac) * amplitude."""
    t, v = np.asarray(t), np.asarray(v)
    i_up = int(np.argmax(np.diff(v) / np.diff(t)))
    i_pk = i_up + int(np.argmax(v[i_up:i_up + int(len(v) * 0.1) + 2]))
    thresh = v[0] + (1 - frac) * (v[i_pk] - v[0])
    after = np.flatnonzero(v[i_pk:] < thresh)
    if not len(after):
        return float("nan")
    j = i_pk + after[0]
    tj = t[j - 1] + (thresh - v[j - 1]) * (t[j] - t[j - 1]) / (v[j] - v[j - 1])
    return float(tj - t[i_up])


def steady_state(model, factors, cl=1000.0, n_beats=500, base=None):
    """Pace a copy of ``model`` with ``factors`` for ``n_beats`` and return
    (state, time, voltage of one more beat, biomarkers)."""
    m = apply_factors(model.clone(), factors, base or base_values(model))
    sim = myokit.Simulation(m, protocol(cl))
    sim.pre(n_beats * cl)
    state = sim.state()
    tq, vq, cq = qnames(m)
    log = sim.run(cl, log=[tq, vq, cq], log_interval=0.1)
    t = np.asarray(log[tq])
    t = t - t[0]
    v = np.asarray(log[vq])
    cai = np.asarray(log[cq])
    markers = {"apd90_ms": apd(t, v, 0.9), "apd50_ms": apd(t, v, 0.5), "v_rest_mV": float(v[0]),
               "v_peak_mV": float(v.max()), "cai_peak_uM": float(cai.max() * 1e3)}
    return state, t, v, markers
