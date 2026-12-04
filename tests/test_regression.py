"""Regression guards. Any change that makes the simulation faster must still pass these.

Why this file exists
--------------------
The obvious way to speed up a tissue simulation is to raise the time step. For this
model that is exactly the wrong lever: myokit's tissue solvers use forward Euler, and
at dt >= 0.0025 ms ORd's subspace calcium (cass) runs away to millimolar levels in
cells excited by their *neighbours* rather than by the stimulus. Mid-wall cells then
never repolarise. It looks like an arrhythmia. It is a numerical artefact, it does not
crash, and every downstream result silently inherits it.

So: optimise freely, but these tests must stay green.

    pytest tests/                 # fast guards only (~2 min)
    pytest tests/ --runslow       # includes the tissue numerics guard (~25 min)

If a test fails after a change that was only meant to be faster, the change is wrong,
not the test. If a test fails after a deliberate change to the *model* (a different
conductance table, a different cell model), update the reference values in
results/apd_control.json in the same commit, and say in the commit message why they moved.
"""
import json
from pathlib import Path

import numpy as np
import pytest

from chanmap.cellmodel import base_values, load_ord
from chanmap.single_cell import apd, steady_state
from chanmap.tables import LAYERS, SEXES, layer_factors

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = json.loads((ROOT / "results" / "apd_control.json").read_text())

# Single-cell APD90 is reproducible to well under a millisecond run to run (CVODES,
# fixed pre-pacing). 1 ms of slack catches real regressions without flagging noise.
APD_TOL_MS = 1.0


@pytest.fixture(scope="module")
def model():
    return load_ord()


@pytest.mark.parametrize("sex", SEXES)
@pytest.mark.parametrize("layer", LAYERS)
def test_single_cell_apd90_unchanged(model, sex, layer):
    """Each sex x layer action potential still has the APD90 we recorded.

    Guards the cell model, the Peirlinck sex x layer table, and the APD measurement
    against accidental change. These six numbers are the basis of every later result.
    """
    expected = REFERENCE["results"][f"{sex}_{layer}"]["apd90_ms"]
    factors = layer_factors(sex, layer)
    _, t, v, markers = steady_state(model, factors, cl=REFERENCE["cl_ms"],
                                    n_beats=REFERENCE["beats"], base=base_values(model))
    assert markers["apd90_ms"] == pytest.approx(expected, abs=APD_TOL_MS)


def test_female_cells_repolarise_later_in_every_layer(model):
    """The central physiological claim, as a test: female APD90 > male APD90, every layer.

    Cheap because it reads the recorded reference rather than re-simulating. If the
    reference values are ever updated, this still has to hold or the model is wrong.
    """
    for layer in LAYERS:
        male = REFERENCE["results"][f"male_{layer}"]["apd90_ms"]
        female = REFERENCE["results"][f"female_{layer}"]["apd90_ms"]
        assert female > male, f"{layer}: female {female:.1f} ms not longer than male {male:.1f} ms"


@pytest.mark.slow
def test_propagated_mid_cell_matches_single_cell_apd(model):
    """THE numerics guard. A mid-wall cell excited by its neighbours in tissue must
    repolarise like the same cell paced alone.

    At the correct step size (dt = 0.001 ms) these agree closely. At the solver's
    default 0.005 ms, or anything >= 0.0025 ms, the tissue cell's calcium runs away
    and it never repolarises -- so this test fails loudly instead of the error leaking
    into the identifiability results.

    Slow (~25 min): a 300-beat pre-pace per layer plus a tissue beat.
    """
    from chanmap.strand import simulate_strand

    sex = "male"
    run = simulate_strand(model, sex, tissue_beats=1, dt=0.001)
    mid = run["layers"] == "mid"
    # a mid cell away from the layer boundaries, so it is neighbour-excited and not
    # dominated by electrotonic load from the adjacent layers
    idx = int(np.flatnonzero(mid)[len(np.flatnonzero(mid)) // 2])
    tissue_apd = apd(run["t"], run["v"][:, idx], 0.9)

    assert np.isfinite(tissue_apd), (
        "mid-wall cell never repolarised in tissue -- this is the forward-Euler calcium "
        "blow-up. Check that dt <= 0.001 ms."
    )
    single = REFERENCE["results"][f"{sex}_mid"]["apd90_ms"]
    # Tissue APD legitimately differs from single-cell APD because coupling pulls the
    # layers together (README finding 3). The point of this test is that it stays in a
    # physiological range, not that it matches exactly: the failure mode being guarded
    # against produces no repolarisation at all, or APD inflated by hundreds of ms.
    assert 0.6 * single < tissue_apd < 1.4 * single, (
        f"propagated mid-cell APD90 {tissue_apd:.1f} ms is far from the single-cell "
        f"{single:.1f} ms -- suspect the time step."
    )
