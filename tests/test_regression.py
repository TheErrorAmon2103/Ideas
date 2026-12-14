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


# ---------------------------------------------------------------------------
# Table provenance. These are arithmetic, not simulation, so they are cheap; they
# exist because docs/sex-tables.md makes claims about where the published numbers
# came from, and a claim that is only in prose rots. See that file for the working.

def test_ord_layer_matches_the_cellml(model):
    """ORD_LAYER must be what the model actually does, not what we remember."""
    import myokit.formats
    from chanmap.cellmodel import TARGETS
    from chanmap.config import ORD_PATH
    from chanmap.tables import ORD_LAYER

    vals = {}
    for ct, name in ((0, "endo"), (1, "epi"), (2, "mid")):
        m = myokit.formats.importer("cellml").model(str(ORD_PATH))
        m.get("environment.celltype").set_rhs(ct)
        vals[name] = {k: m.get(q).eval() for k, q in TARGETS.items()}
    for cur, (epi, mid) in ORD_LAYER.items():
        endo = vals["endo"][cur]
        assert vals["epi"][cur] / endo == pytest.approx(epi, abs=1e-9), f"{cur} epi"
        if cur != "Jrel":          # its celltype factor sits on ryr.Jrel_inf, not on the
            assert vals["mid"][cur] / endo == pytest.approx(mid, abs=1e-9), f"{cur} mid"


def test_yang_clancy_is_two_layer_and_normalised_to_male_endo():
    from chanmap.tables import YANG_CLANCY_2012, table_layers

    assert table_layers(YANG_CLANCY_2012) == ("endo", "epi")
    for cur, col in YANG_CLANCY_2012.items():
        assert ("male", "mid") not in col, f"{cur} has a mid cell it should not have"
        assert col[("male", "endo")] == 1.0, f"{cur}: male endo is their reference, must be 1"


def test_yang_clancy_epi_is_their_ratio_times_ords_own_layer_factor():
    """Spot-check the convention conversion documented in tables.py."""
    from chanmap.tables import YANG_CLANCY_2012 as Y

    assert Y["Ito"][("male", "epi")] == pytest.approx(0.60 * 4.0)     # Kv1.4 x ORd's Ito epi
    assert Y["IKr"][("female", "epi")] == pytest.approx(0.875 * 1.3)  # hERG x ORd's IKr epi
    assert Y["IKs"][("female", "endo")] == pytest.approx(0.83)        # endo takes no conversion
    assert Y["INaCa"][("female", "epi")] == pytest.approx(1.1)        # unscaled by them: ORd only


def test_peirlinck_mid_column_is_endo_times_ords_mid_factor():
    """The finding in docs/sex-tables.md sec. 3 and 4, as an executable claim.

    Gaborit 2010 sampled epicardium and endocardium only (PMID 20600101), so there is no
    midmyocardial measurement behind Peirlinck's mid column. Eleven of twelve rows are the
    endocardial ratio times O'Hara-Rudy's own mid factor, to the last published digit. The
    twelfth, IpCa, is the endocardial ratio times 2.5 -- which is ICaL's mid factor, and no
    other current's. If this test starts failing, the table was edited; read sec. 4 before
    deciding the test is wrong.
    """
    from chanmap.tables import ORD_LAYER, PEIRLINCK_2021 as P, SEXES

    for cur, col in P.items():
        f = 1.7 if cur == "Jrel" else ORD_LAYER[cur][1]
        for sex in SEXES:
            endo, mid = col[(sex, "endo")], col[(sex, "mid")]
            if cur == "IpCa":
                assert mid / endo == pytest.approx(2.5, abs=0.01), "IpCa anomaly changed"
            else:
                assert mid == pytest.approx(endo * f, abs=0.011), f"{cur} {sex}"
