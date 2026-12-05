"""Sex x transmural-layer scaling factors and channelopathy perturbations.

PEIRLINCK_2021 is Table 1 of Peirlinck, Sahli Costabal & Kuhl, "Sex differences
in drug-induced arrhythmogenesis", Front Physiol 2021;12:708435
(doi:10.3389/fphys.2021.708435). Factors multiply the *endocardial* baseline
O'Hara-Rudy conductances, so they already contain the model's own transmural
differences (e.g. I_to x4 in epi/mid). They derive from the Gaborit 2010
transcript data (20 human hearts) via Yang & Clancy 2012. Other published
tables disagree (Yang & Clancy 2012 supplement; Doherty 2025 endo-only), so the
choice is a modelling assumption to report.

CORRECTION, 5 Dec 2026 (verified against the paper, not a summary). This table
previously mapped the published "IpCa" row onto the L-type calcium permeability
(ICaL.PCa). That was WRONG, and it mattered: the row runs 0.70-3.17, so ICaL was
being scaled by up to 3.17x when Peirlinck intend no sex or layer scaling of
ICaL at all. Peirlinck sec. 2.2.1 says in plain words: "the mRNA expression of
ATP2B4 (Ca2+ ATPase 4) to scale the sarcolemmal calcium pump current IpCa", and
their supplementary gene table heads the same row "Ca2+ ATPase 4". ATP2B4 is
PMCA4, a plasma-membrane calcium PUMP, not the L-type channel (CACNA1C). There
is no ICaL row anywhere in Table 1 or the gene table; ICaL appears in that paper
only as a current drugs block. The factor now acts on IpCa.GpCa, and ICaL
carries no sex/layer factor, which is Peirlinck's intent.

All 72 numeric values were transcribed correctly; the error was in what one row
MEANS. The label is genuinely confusing, because ORd's own L-type permeability
parameter is named PCa.

"Ca release" scales RyR release and "Ca uptake" scales SERCA.
"""

LAYERS = ("endo", "mid", "epi")
SEXES = ("male", "female")

# current -> {(sex, layer): factor}
_ROWS = {
    #          M epi  M mid  M endo  F epi  F mid  F endo
    "INaL":  (0.77, 1.06, 1.06, 0.65, 0.93, 0.93),
    "Ito":   (4.00, 4.00, 1.00, 4.00, 4.00, 1.00),
    "IpCa":  (0.70, 1.97, 0.79, 1.26, 3.17, 1.27),
    "IKr":   (1.20, 0.88, 1.10, 0.96, 0.70, 0.87),
    "IKs":   (1.16, 1.10, 1.10, 0.93, 0.88, 0.88),
    "IK1":   (1.07, 1.39, 1.07, 0.76, 1.18, 0.91),
    "INaCa": (1.10, 1.41, 1.01, 1.07, 1.38, 0.99),
    "INaK":  (0.92, 0.70, 1.00, 0.87, 0.70, 1.00),
    "IKb":   (0.82, 1.25, 1.25, 0.42, 0.68, 0.68),
    "Jrel":  (1.13, 1.68, 0.99, 0.89, 1.72, 1.01),
    "Jup":   (1.33, 0.94, 0.94, 1.85, 1.08, 1.08),
    "CMDN":  (0.97, 0.92, 0.92, 1.28, 1.11, 1.11),
}
_COLS = [("male", "epi"), ("male", "mid"), ("male", "endo"),
         ("female", "epi"), ("female", "mid"), ("female", "endo")]

PEIRLINCK_2021 = {cur: dict(zip(_COLS, vals)) for cur, vals in _ROWS.items()}


def layer_factors(sex, layer, table=PEIRLINCK_2021):
    """{current: factor} for one sex and layer."""
    return {cur: col[(sex, layer)] for cur, col in table.items()}


# Tissue-level sex differences used by Peirlinck 2021: monodomain diffusivity
# (attributed to ~50% lower connexin-43 in women) and a 90% isometric scaling of
# the female heart. Diffusivities in cm^2/ms (0.108 mm^2/ms = 0.00108 cm^2/ms).
DIFFUSIVITY = {"male": 0.00108, "female": 0.00072}
SIZE_SCALE = {"male": 1.0, "female": 0.9}

# Channelopathy perturbations, applied on top of the sex x layer factors. These
# are modelling choices, not measured values: heterozygous loss of function is
# taken as ~50% current; LQT3 as a gain of late I_Na; Brugada as reduced peak
# I_Na with the (epicardial) I_to the published mechanism depends on.
CHANNELOPATHIES = {
    "control": {},
    "LQT1": {"IKs": 0.5},
    "LQT2": {"IKr": 0.5},
    "LQT3": {"INaL": 3.0},
    "BrS": {"INa": 0.5, "Ito": 1.5},
}
