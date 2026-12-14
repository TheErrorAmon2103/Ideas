"""Sex x transmural-layer scaling factors and channelopathy perturbations.

PEIRLINCK_2021 is Table 1 of Peirlinck, Sahli Costabal & Kuhl, "Sex differences
in drug-induced arrhythmogenesis", Front Physiol 2021;12:708435
(doi:10.3389/fphys.2021.708435). Factors multiply the *endocardial* baseline
O'Hara-Rudy conductances, so they already contain the model's own transmural
differences (e.g. I_to x4 in epi/mid). They derive from the Gaborit 2010
transcript data (20 human hearts) via Yang & Clancy 2012.

CORRECTION, 14 Dec 2026. This docstring used to say that "other published tables
disagree (Yang & Clancy 2012 supplement; Doherty 2025 endo-only)". For Yang &
Clancy that is wrong, and it understated how dependent this table is on theirs.
Having now read their Table S1 (supplementary PDF, not the article HTML), six of
the twelve rows below are their numbers multiplied by one constant per row, and
the whole mid column is the endocardial ratio times O'Hara-Rudy's own mid-cell
factor -- Gaborit sampled endocardium and epicardium only, and Yang & Clancy
build no mid cell. Only I_to and I_NaK genuinely differ. One row, I_pCa, has a
mid value that matches neither: see docs/sex-tables.md, which also records a
consequence for I_CaL that is not yet fixed.

CORRECTION, 5 Dec 2026 (verified against the paper, not a summary). This table
previously mapped the published "IpCa" row onto the L-type calcium permeability
(ICaL.PCa). That was WRONG, and it mattered: the row runs 0.70-3.17, so ICaL was
being scaled by up to 3.17x when Peirlinck intend no sex or layer scaling of
ICaL at all. (That last clause is the part now in question -- Peirlinck's Table 1
lists only the expression-scaled currents, which is not the same as saying ICaL
keeps no transmural factor; see docs/sex-tables.md sec. 5.) Peirlinck sec. 2.2.1
says in plain words: "the mRNA expression of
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


# ---------------------------------------------------------------------------
# O'Hara-Rudy's OWN transmural factors, read out of the CellML on 14 Dec 2026 by
# setting environment.celltype to 0/1/2 and evaluating each TARGETS variable
# (scratch script in docs/sex-tables.md). Jrel is the exception: its celltype
# factor sits on ryr.Jrel_inf, not on the Jrel_scaling_factor this repo scales,
# so the 1.7 below was read from the CellML's piecewise directly.
ORD_LAYER = {               # epi/endo, mid/endo
    "INa":   (1.0, 1.0),
    "INaL":  (0.6, 1.0),
    "Ito":   (4.0, 4.0),
    "ICaL":  (1.2, 2.5),
    "IpCa":  (1.0, 1.0),
    "IKr":   (1.3, 0.8),
    "IKs":   (1.4, 1.0),
    "IK1":   (1.2, 1.3),
    "INaCa": (1.1, 1.4),
    "INaK":  (0.9, 0.7),
    "IKb":   (0.6, 1.0),
    "Jrel":  (1.0, 1.7),
    "Jup":   (1.3, 1.0),
    "CMDN":  (1.3, 1.0),
}

# Yang PC & Clancy CE, "In silico prediction of sex-based differences in human
# susceptibility to cardiac ventricular tachyarrhythmias", Front Physiol
# 2012;3:360 (doi:10.3389/fphys.2012.00360), supplementary Table S1, read in
# full on 14 Dec 2026 from the Europe PMC copy of Data_Sheet_1.PDF.
#
# Their "Ratio" rows, verbatim, relative to the male ENDOCARDIAL cell ("male
# endocardial is always '1'"). Two layers only: Yang & Clancy build male epi,
# male endo, female epi and female endo cells and NO midmyocardial cell.
_YC_RATIO = {               # (male epi, female epi, male endo, female endo)
    "IKs":  (1.04,  0.87,  1.0, 0.83),   # MinK/KCNE1, 1/3 of channel activity
    "IKr":  (1.09,  0.875, 1.0, 0.79),   # hERG
    "IK1":  (0.98,  0.74,  1.0, 0.86),   # Kir2.3, 1/3 of channel activity
    "Ito":  (0.60,  0.26,  1.0, 0.64),   # Kv1.4 (their I_to,s; see caveat below)
    "INaK": (0.94,  0.70,  1.0, 0.79),   # ATPase, 1/3 alpha1 + 2/3 alpha3
    "IpCa": (0.88,  1.60,  1.0, 1.60),   # PMCA4 only
    "Jup":  (1.42,  1.97,  1.0, 1.15),   # SERCA2
    "CMDN": (1.07,  1.41,  1.0, 1.21),   # CALM3, 2/3 of activity
}
# Caveat on the I_to row: Yang & Clancy's ratio is for Kv1.4, which carries the
# SLOW transient outward current. ORd's single I_to is Kv4.3-like. Mapping one
# onto the other is our assumption, not theirs.

# Yang & Clancy's ratios multiply each cell type's OWN O'Hara-Rudy conductance,
# whereas this repo (following Peirlinck) pins celltype to 0 and multiplies the
# ENDOCARDIAL value for every layer. Converting between the two conventions is a
# multiplication by ORd's own layer factor, done here rather than by hand so
# there is nothing to mistranscribe. Currents Yang & Clancy do not scale by
# expression (INaL, ICaL, INaCa, IKb, Jrel) keep ORd's layer factor and carry no
# sex difference.
YANG_CLANCY_2012 = {}
for _cur, (_epi, _mid) in ORD_LAYER.items():
    if _cur == "INa":
        continue                                  # no layer or sex dependence
    _me, _fe, _mn, _fn = _YC_RATIO.get(_cur, (1.0, 1.0, 1.0, 1.0))
    YANG_CLANCY_2012[_cur] = {
        ("male", "epi"):   _me * _epi,
        ("male", "endo"):  _mn,
        ("female", "epi"): _fe * _epi,
        ("female", "endo"): _fn,
    }
del _cur, _epi, _mid, _me, _fe, _mn, _fn

#: Tables selectable from the command line. Yang & Clancy has no mid cell, so
#: runs against it must restrict themselves to ("endo", "epi").
TABLES = {"peirlinck": PEIRLINCK_2021, "yang_clancy": YANG_CLANCY_2012}


def table_layers(table):
    """The layers ``table`` actually defines, in endo->epi order."""
    cols = set().union(*(set(col) for col in table.values()))
    return tuple(l for l in LAYERS if all((s, l) in cols for s in SEXES))
