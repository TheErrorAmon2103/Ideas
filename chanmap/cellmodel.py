"""Load the O'Hara-Rudy model and make its conductances settable per cell."""
import urllib.request

import myokit
import myokit.formats

from .config import ORD_PATH, ORD_URL

# Short name -> model variable that scales that current/flux. Each is rewritten
# to a plain constant equal to its endocardial value, so scaling factors (and
# OpenCL per-cell fields) act directly on it.
TARGETS = {
    "INa": "INa.GNa",
    "INaL": "INaL.GNaL",
    "Ito": "Ito.Gto",
    "ICaL": "ICaL.PCa",
    "IpCa": "IpCa.GpCa",        # sarcolemmal Ca pump (PMCA); see tables.py
    "IKr": "IKr.GKr",
    "IKs": "IKs.GKs",
    "IK1": "IK1.GK1",
    "INaCa": "INaCa_i.Gncx",
    "INaK": "INaK.Pnak",
    "IKb": "IKb.GKb",
    "Jrel": "ryr.Jrel_scaling_factor",
    "Jup": "SERCA.upScale",
    "CMDN": "intracellular_ions.cmdnmax",
}


def download_ord(path=ORD_PATH, url=ORD_URL):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading O'Hara-Rudy CellML -> {path}")
        urllib.request.urlretrieve(url, path)
    return path


def load_ord(path=None, stim_amplitude=-80.0):
    """Return a myokit model of endocardial ORd with:

    - every TARGETS variable a literal (its endocardial value),
    - the stimulus driven by the protocol (``pace`` binding, amplitude in A/F),
    - a ``diffusion_current`` variable in dV/dt so tissue simulations can couple cells.
    """
    model = myokit.formats.importer("cellml").model(str(path or download_ord()))
    model.get("environment.celltype").set_rhs(0)
    for qname in TARGETS.values():
        var = model.get(qname)
        var.set_rhs(myokit.Number(var.eval(), var.unit()))

    mem = model.get("membrane")
    pace = mem.add_variable_allow_renaming("pace")
    pace.set_rhs(0)
    pace.set_binding("pace")
    istim = mem.get("Istim")
    istim.set_rhs(f"pace * {stim_amplitude} [A/F]")
    for name in ("i_Stim_Start", "i_Stim_End", "i_Stim_Amplitude", "i_Stim_Period", "i_Stim_PulseDuration"):
        if mem.has_variable(name):
            mem.remove_variable(mem.get(name))
    idiff = mem.add_variable_allow_renaming("i_diff")
    idiff.set_unit(istim.unit())
    idiff.set_rhs(myokit.Number(0, istim.unit()))
    idiff.set_binding("diffusion_current")
    v = mem.get("v")
    v.set_rhs(myokit.Minus(v.rhs(), myokit.Name(idiff)))
    v.set_label("membrane_potential")
    # The OpenCL tissue solver needs components without circular references.
    if model.has_interdependent_components():
        model.resolve_interdependent_components()
    model.validate()
    return model


def qnames(model):
    """Current names of time, membrane potential and intracellular calcium
    (resolving component cycles can move variables between components)."""
    cai = next(v for v in model.states() if v.name() == "cai")
    return model.time().qname(), model.label("membrane_potential").qname(), cai.qname()


def base_values(model):
    """{short name: endocardial value} for every scalable target."""
    return {k: model.get(q).eval() for k, q in TARGETS.items()}


def apply_factors(model, factors, base=None):
    """Set each target to base x factor (factors missing from the dict stay at 1)."""
    base = base or base_values(model)
    for k, q in TARGETS.items():
        model.get(q).set_rhs(base[k] * factors.get(k, 1.0))
    return model
