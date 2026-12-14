# Where the sex x layer table comes from

Written 14 December 2026, after reading Yang & Clancy 2012 in full — including the
supplementary file, which is where the numbers actually live.

The short version: **Peirlinck 2021's Table 1 and Yang & Clancy 2012's Table S1 are not two
independent tables.** Six of Peirlinck's twelve rows are Yang & Clancy's numbers multiplied by a
single constant, and Peirlinck's midmyocardial column contains no measured data at all — it is the
endocardial ratio multiplied by O'Hara-Rudy's own mid-cell factor. One row does not fit that
pattern, and the number it uses belongs to a different current.

## 1. What Yang & Clancy 2012 actually report

Yang PC, Clancy CE, "In silico prediction of sex-based differences in human susceptibility to
cardiac ventricular tachyarrhythmias", *Front Physiol* 2012;3:360
([doi:10.3389/fphys.2012.00360](https://doi.org/10.3389/fphys.2012.00360), open access).

The article HTML contains **no scaling factors**. They are in supplementary `Data_Sheet_1.PDF`,
reachable from the Europe PMC copy of PMC3442371 (`.../webservices/rest/PMC3442371/supplementaryFiles`).
Table S1 is titled "Sex-based differences in ion channel subunit expression from non-diseased
ventricles", footnoted **"Ratios are relative to the male endocardial cell."**

Their base model: "The model formulation for the baseline male endocardial cell was the
O'Hara-Rudy endocardial model cell (O'Hara et al., 2011)." Four cells are built — male endo, male
epi, female endo, female epi — and "male epicardial and female endocardial and epicardial
conductances were scaled relative to this baseline". **There is no midmyocardial cell anywhere in
the paper.**

The "Ratio" rows, verbatim:

| Model target | Gene used | Male epi | Female epi | Male endo | Female endo |
|---|---|---|---|---|---|
| I_Ks | MinK (KCNE1), 1/3 of activity | 1.04 ± 0.04 | 0.87 ± 0.14 | 1 ± 0.12 | 0.83 ± 0.07 |
| I_Kr | hERG (Kv11.1) | 1.09 ± 0.039 | 0.875 ± 0.25 | 1 ± 0.33 | 0.79 ± 0.39 |
| I_K1 | Kir2.3, 1/3 of activity | 0.98 ± 0.12 | 0.74 ± 0.04 | 1 ± 0.09 | 0.86 ± 0.077 |
| I_to,s | Kv1.4 | 0.6 ± 0.16 | 0.26 ± 0.19 | 1 ± 0.2 | 0.64 ± 0.26 |
| I_NaK | ATPase, 1/3 α1 + 2/3 α3 | 0.94 ± 0.18 | 0.7 ± 0.3 | 1.0 ± 0.2 | 0.79 ± 0.26 |
| I_pCa | PMCA4 only | 0.88 ± 0.13 | 1.6 ± 0.6 | 1. ± 0.27 | 1.6 ± 0.89 |
| I_up | SERCA2 | 1.42 ± 0.04 | 1.97 ± 0.55 | 1 ± 0.28 | 1.15 ± 0.5 |
| Calmodulin | CALM3, 2/3 of activity | 1.07 ± 0.12 | 1.41 ± 0.2 | 1 ± 0.1 | 1.21 ± 0.14 |
| Gap junction | Cx43 | 0.94 ± 0.3 | 0.61 ± 0.24 | 1.0 ± 0.26 | 0.68 ± 0.28 |

Two things to carry forward. **Their I_to row is Kv1.4, the *slow* transient outward current**;
ORd has a single Kv4.3-like I_to. Mapping one onto the other is our assumption, not theirs. And
the Cx43 row is where Peirlinck's diffusivity ratio comes from: 0.68 published, and Peirlinck's
0.00072/0.00108 = 0.667.

On provenance, they are explicit that these are transcripts, not currents: "we used mRNA
expression data as a surrogate for actual electrophysiological recordings of ionic currents because
such recordings are not yet available", and "we acknowledge that these data are less definitive
than electrophysiological recordings." The source is Gaborit et al., verified from their PubMed
record (PMID 20600101):

> Gaborit N, Varro A, Le Bouter S, Szuts V, Escande D, Nattel S, Demolombe S. "Gender-related
> differences in ion-channel and transporter subunit expression in non-diseased human hearts."
> *J Mol Cell Cardiol* 2010;49(4):639-46. doi:10.1016/j.yjmcc.2010.06.005

Their abstract states the sampling in one sentence, and it is the sentence this whole project turns
on: they measured 79 genes "in **epicardial and endocardial** tissue samples from non-diseased
transplant donors (10 males, 10 females)." Twenty hearts, **two layers**. Their other reported
findings cross-check Table S1 cleanly — reduced HERG, minK, Kir2.3, Kv1.4 and connexin43 in female
hearts, "increased expression of calmodulin-3", and "an isoform switch in Na(+)/K(+)-ATPase,
expressing more of the alpha1 and less of the alpha3 subunit than male hearts".

## 2. Peirlinck 2021 is this table, rescaled

Peirlinck's male endocardial column is not all 1, so the two look different at a glance. Divide one
by the other cell by cell and most rows collapse to a single constant:

| Row | Peirlinck / Yang & Clancy, four cells | Spread | Verdict |
|---|---|---|---|
| I_Kr | 1.1009, 1.0971, 1.1000, 1.1013 | 0.4% | same numbers x 1.10 |
| I_up | 0.9366, 0.9391, 0.9400, 0.9391 | 0.4% | same numbers x 0.94 |
| I_pCa | 0.7955, 0.7875, 0.7900, 0.7937 | 1.0% | same numbers x 0.79 |
| CMDN | 0.9065, 0.9078, 0.9200, 0.9174 | 1.5% | same numbers x 0.92 |
| I_Ks | 1.1154, 1.0690, 1.1000, 1.0602 | 5.1% | same numbers x ~1.10 |
| I_K1 | 1.0918, 1.0270, 1.0700, 1.0581 | 6.1% | nearly, x ~1.07 |
| I_NaK | 0.9787, 1.2429, 1.0000, 1.2658 | 25.6% | **genuinely different** |
| I_to | 6.6667, 15.3846, 1.0000, 1.5625 | 234% | **genuinely different** |

Peirlinck's I_to row is `(4.00, 4.00, 1.00, 4.00, 4.00, 1.00)` — that is ORd's own transmural
factor with **no sex difference at all**, discarding Yang & Clancy's Kv1.4 ratio. Their I_NaK row
likewise drops the sex difference in endo and mid. And four Peirlinck rows (I_NaL, I_NaCa, I_Kb,
J_rel) have no counterpart in Yang & Clancy.

## 3. The mid column contains no measured data

Gaborit sampled epicardium and endocardium, and nothing between them (§1), so Yang & Clancy's
table has two layers. Peirlinck nonetheless publish a midmyocardial column. No measurement behind
it exists. Testing `mid = endo x (ORd's own mid/endo factor)`:

| Row | ORd mid factor | M endo | predicted | published | F endo | predicted | published |
|---|---|---|---|---|---|---|---|
| I_NaL | 1.0 | 1.06 | 1.060 | 1.06 | 0.93 | 0.930 | 0.93 |
| I_to | 4.0 | 1.00 | 4.000 | 4.00 | 1.00 | 4.000 | 4.00 |
| **I_pCa** | **1.0** | 0.79 | **0.790** | **1.97** | 1.27 | **1.270** | **3.17** |
| I_Kr | 0.8 | 1.10 | 0.880 | 0.88 | 0.87 | 0.696 | 0.70 |
| I_Ks | 1.0 | 1.10 | 1.100 | 1.10 | 0.88 | 0.880 | 0.88 |
| I_K1 | 1.3 | 1.07 | 1.391 | 1.39 | 0.91 | 1.183 | 1.18 |
| I_NaCa | 1.4 | 1.01 | 1.414 | 1.41 | 0.99 | 1.386 | 1.38 |
| I_NaK | 0.7 | 1.00 | 0.700 | 0.70 | 1.00 | 0.700 | 0.70 |
| I_Kb | 1.0 | 1.25 | 1.250 | 1.25 | 0.68 | 0.680 | 0.68 |
| J_rel | 1.7 | 0.99 | 1.683 | 1.68 | 1.01 | 1.717 | 1.72 |
| J_up | 1.0 | 0.94 | 0.940 | 0.94 | 1.08 | 1.080 | 1.08 |
| CMDN | 1.0 | 0.92 | 0.920 | 0.92 | 1.11 | 1.110 | 1.11 |

Eleven of twelve rows reproduce to the last published digit. So Peirlinck's mid column carries **no
sex-and-layer information that is not already in the endocardial column** — it is the endocardial
sex ratio wearing ORd's mid-cell clothing. Any "sex x layer" claim about the mid cell in this
project rests on endocardial data.

(ORd's own factors were read out of the CellML by setting `environment.celltype` to 0/1/2 and
evaluating each target. J_rel is the exception: its celltype factor sits on `ryr.Jrel_inf`, not on
the `Jrel_scaling_factor` this repo scales, and the 1.7 above was read from the CellML's piecewise
directly. Both are recorded in `chanmap/tables.py` as `ORD_LAYER`.)

## 4. The one row that does not fit, and where its number comes from

I_pCa mid / I_pCa endo is **2.4937 (men) and 2.4961 (women)**. ORd gives I_pCa no celltype
dependence whatsoever — `IpCa` is the only current component in the CellML with zero `celltype`
mentions. The ORd mid factor equal to 2.5 is **I_CaL's**, and it is the only one.

This is inference, not something Peirlinck state, but the arithmetic is hard to explain otherwise:
the published mid value of the I_pCa row appears to have been produced by pushing the ATP2B4
endocardial ratio through I_CaL's celltype switch. Both sexes are truncated the same way
(0.79 x 2.5 = 1.975 printed as 1.97; 1.27 x 2.5 = 3.175 printed as 3.17), which is what a shared
pipeline would do.

It does **not** reopen the 5 December correction about what the row *means*. Peirlinck's prose is
unambiguous — "the mRNA expression of ATP2B4 (Ca2+ ATPase 4) to scale the sarcolemmal calcium pump
current IpCa" — and ATP2B4 is PMCA4. Yang & Clancy's own table confirms it, listing PMCA1 and
PMCA4 and nothing resembling CACNA1C. The gene attribution is settled. What is now in doubt is the
mid-cell *value*: 1.97 and 3.17 are a 2.5x boost of the sarcolemmal calcium pump that neither the
gene data nor ORd's physiology accounts for.

This matters for a result we report. The abstract's "robust sex differences were confined to
calcium handling and I_Ks" includes I_pCa, whose female/male mid ratio (3.17/1.97 = 1.61) is
inherited unchanged from the endocardial ratio — so the *sex* part survives, but the *layer* part
of it is an artefact of the source table.

## 5. A bug this uncovered: the epi and mid cells have endocardial I_CaL

Peirlinck's table is designed to be applied to the endocardial baseline with `celltype` pinned to 0
— section 3 above proves it, since the mid column already contains ORd's mid factors. This repo
does exactly that. But a current with **no row in the table gets no transmural factor at all**, and
I_CaL has no row. ORd gives `ICaL.PCa` a celltype factor of 1.2 (epi) and 2.5 (mid). Both are
currently being discarded.

Measured cost, APD90 at CL 1000 ms, 300 pre-paced beats:

| | current | with ORd's I_CaL factor | change |
|---|---|---|---|
| male endo | 246.28 | 246.28 | 0.00 ms |
| male mid | 289.42 | 310.27 | **+20.85 ms** |
| male epi | 237.34 | 241.80 | +4.46 ms |
| female endo | 302.80 | 302.80 | 0.00 ms |
| female mid | 346.01 | 365.61 | **+19.60 ms** |
| female epi | 282.50 | 288.18 | +5.68 ms |

Peak intracellular calcium in the mid cell is worse than the APD: 0.384 vs 1.048 µM in men,
0.502 vs 1.186 µM in women — roughly a third of what ORd's mid cell should produce. The
mid-to-endo APD90 gradient changes from 43.1 to 64.0 ms in men.

**This is not fixed yet, and should not be fixed silently.** Two questions have to be answered
first, and the second depends on how §4 is resolved:

1. Does Peirlinck run I_CaL with ORd's celltype factor? Their Table 1 lists only the
   expression-scaled currents, so the table alone cannot say. The §4 anomaly is indirect evidence
   that the switch was live in their pipeline — a 2.5 cannot leak out of a switch that is off.
2. If I_CaL's 2.5 is restored *and* I_pCa's suspect 1.97/3.17 is kept, the mid cell carries 2.5x on
   both. That may be exactly what Peirlinck's model does, or it may double-count.

Until that is settled, every number in this repo is conditional on a mid cell with endocardial
I_CaL. Reported results are internally consistent and reproducible; they are not ORd's mid cell.

## 6. What this does to the planned "table variant" test

`ROADMAP.md` item 1 proposed re-running the cell-level analysis under Yang & Clancy's table to show
the sex differences are not table-specific. That test is **much weaker than it looked**, and the
roadmap should say so:

- Six of twelve rows are the same numbers up to a per-current constant. A constant rescale of a
  conductance moves the operating point but barely rotates the sensitivity vectors, which is what
  collinearity measures.
- Yang & Clancy have no mid cell, so the three-layer observation model cannot be built from their
  table at all without inventing a mid row the same way Peirlinck did.
- The honest test is therefore two-layer (endo + epi) only, and it is a test of two rows (I_to,
  I_NaK) plus the removal of sex scaling from four others — not of an independent table.

`chanmap/tables.py` now carries `YANG_CLANCY_2012`, built by multiplying the verbatim Table S1
ratios by `ORD_LAYER` rather than by hand, with endo and epi only. `run_cell_identifiability.py`
takes `--table` and `--layers`. The comparison run is in `docs/separability.md`.

A genuinely independent table means Doherty 2025 (endocardium only, so also two-layer) or new
electrophysiological measurements. Neither is a day's work.

## 7. The comparison run, and what it shows

`run_cell_identifiability.py` now takes `--table` and `--layers`. Both arms below are **endo + epi
only**, so the layer set cannot confound the table comparison. 13 parameters, 10% step, 1 mV noise,
300 pre-paced beats at CL 1000 ms, about 8 minutes of compute for the pair.

Note before reading the numbers: **neither arm is the configuration the abstract reports.** Dropping
the mid cell costs a lot on its own — under Peirlinck the worst three-parameter γ goes from 12.28
to 19.03 in men and 13.07 to 20.41 in women. This is a fair comparison between two degraded models,
not a re-run of the headline result.

Cramér-Rao SD on log conductance, joint:

| Parameter | M Peirlinck | M Y&C | F Peirlinck | F Y&C | F/M Peirlinck | F/M Y&C | Same direction? |
|---|---|---|---|---|---|---|---|
| I_NaL | 0.1365 | 0.1296 | 0.1381 | 0.1312 | 1.012 | 1.013 | yes |
| I_to | 0.0710 | 0.0942 | 0.0549 | 0.1203 | 0.772 | 1.277 | **no** |
| I_CaL | 0.0417 | 0.0397 | 0.0378 | 0.0365 | 0.907 | 0.918 | yes |
| I_pCa | 3.1643 | 3.9649 | 0.7610 | 1.2594 | 0.240 | 0.318 | yes |
| I_Kr | 0.0105 | 0.0094 | 0.0092 | 0.0097 | 0.878 | 1.026 | **no** |
| I_Ks | 0.3243 | 0.2453 | 0.2134 | 0.2185 | 0.658 | 0.891 | yes |
| I_K1 | 0.0424 | 0.0390 | 0.0358 | 0.0344 | 0.844 | 0.882 | yes |
| I_NaCa | 0.0982 | 0.1405 | 0.0613 | 0.0799 | 0.624 | 0.568 | yes |
| I_NaK | 0.1145 | 0.1037 | 0.0781 | 0.0926 | 0.682 | 0.893 | yes |
| I_Kb | 0.0953 | 0.1259 | 0.1088 | 0.0613 | 1.142 | 0.487 | **no** |
| J_rel | 0.6597 | 0.1703 | 0.1855 | 0.0832 | 0.281 | 0.488 | yes |
| J_up | 0.1423 | 0.0868 | 0.0727 | 0.0412 | 0.511 | 0.475 | yes |
| CMDN | 0.9330 | 0.5703 | 0.1733 | 0.2869 | 0.186 | 0.503 | yes |

**Ten of thirteen sex differences keep their direction. The three that flip are exactly the rows
where the two tables genuinely differ.** That is the result, and it is more informative than a flat
"survived" would have been:

- **I_to** flips 0.772 → 1.277. Peirlinck give I_to *no sex difference at all*; Yang & Clancy give
  it the strongest one in the table (female epi 0.26 against male epi 0.60). A flip is what the
  mechanism predicts.
- **I_Kb** flips 1.142 → 0.487. Yang & Clancy have no I_Kb row, so the variant removes a large
  Peirlinck sex difference (0.82/1.25 against 0.42/0.68). Again predicted.
- **I_Kr** flips 0.878 → 1.026. This one *supports* what the abstract already says. 1.026 is no sex
  difference, and `step-robustness.md` had already found I_Kr's sex difference not resolvable. The
  flip is a sign change in a quantity that is not distinguishable from zero either way.

So the sex differences hold wherever the tables agree and move wherever they disagree. Given §2,
that is close to a tautology — but it is the right tautology, and it means no sex difference in the
robust set is an artefact of one table's arithmetic.

Two claims from the abstract check out explicitly under both tables:

- **I_Kr is the best-determined parameter in both sexes under both tables** (0.0094–0.0105, an order
  of magnitude ahead of everything else). This is the abstract's main positive claim and it does not
  depend on the table.
- **The robust sex differences — calcium handling and I_Ks — all keep their direction.** I_pCa
  0.240 → 0.318, J_rel 0.281 → 0.488, J_up 0.511 → 0.475, CMDN 0.186 → 0.503, I_Ks 0.658 → 0.891.
  Every one still says the quantity is better determined in women; the margins shrink.

One claim does **not** transfer cleanly, and it should be said plainly. Under Peirlinck every worst
subset contains the I_NaL / I_Ks pair (male `INaL|IpCa|IKs` 19.03, female `INaL|IKr|IKs` 20.41).
Under Yang & Clancy, **I_Ks is still in every worst subset but late I_Na is not**: male
`IKr|IKs|IK1` 11.82, female `ICaL|IKs|INaCa` 12.88, with `INaL|IKr|IKs` second at 10.28 in men. The
LQT1/LQT3 confound is therefore *table-sensitive in its ranking*, even though I_Ks is confounded
with something under both. The abstract's γ figures (7.49 / 9.33) come from the three-layer
multi-rate analysis under Peirlinck, so they are not directly contradicted — but a reviewer asking
"is the LQT1/LQT3 confound a property of the table" does not yet have a clean yes.

Overall collinearity is **lower** under Yang & Clancy (worst triple 11.82 / 12.88 against
19.03 / 20.41), and the condition numbers are higher (male 4974 vs 3969, female 1554 vs 992.7).
Their epicardial cell sits further from the endocardial one — I_to 2.40 against Peirlinck's 1.04 in
men, J_up 1.846 and 2.561 against 1.33 and 1.85 — so the two layers carry more independent
information about some parameters while the worst-determined ones get worse.

Raw output: `results/sex_tables/cell_identifiability_peirlinck_2layer.json` and
`results/sex_tables/cell_identifiability_yangclancy.json`.

## 8. Layer by layer

Run after section 7, same settings, each layer observed on its own
(`run_cell_identifiability.py --layers <layer> --tag layer_<layer>`). Worst-3 is the highest
collinearity index over any three-parameter subset; CR(I_Kr) is the Cramer-Rao SD on log
conductance.

| Layers observed | cond M | cond F | worst-3 M | worst-3 F | CR(I_Kr) M | CR(I_Kr) F |
|---|---|---|---|---|---|---|
| endo only | 7752 | 2968 | 29.24 | 26.48 | 0.0194 | 0.0169 |
| **mid only** | **3141** | **1967** | **17.89** | **18.17** | **0.0111** | **0.0109** |
| epi only | 6311 | 3068 | 29.05 | 25.64 | 0.0192 | 0.0249 |
| endo + epi | 3969 | 993 | 19.03 | 20.41 | 0.0105 | 0.0092 |
| all three | 1009 | 612 | 12.28 | 13.07 | 0.0051 | 0.0059 |

Three things follow.

**No single layer makes the problem identifiable.** Every one-layer configuration sits between 18
and 29, above Brun's practical threshold of 10-15. Only all three together fall below it.
Transmural sampling is not a modelling nicety here; it is what makes the parameters recoverable.

**The midmyocardial cell is the most informative layer, by a distance.** On its own it beats endo
and epi on every measure, and roughly matches endo and epi *combined* (17.89 against 19.03).

**The I_Ks / late-I_Na confound is present in every layer.** I_NaL and I_Ks appear together in five
of the six worst triples, both mid cells included. The LQT1/LQT3 problem is not an artefact of one
wall region.

The awkward part, which has to be said alongside the result: **the most informative layer is the one
whose sex factors were never measured** (sec. 3), and it is also the layer most affected by the
I_CaL issue in sec. 5, which costs it about 20 ms of APD90 and two thirds of its calcium transient.
The layer doing the most work in this analysis stands on the weakest footing. That is a reason to
re-run it first once sec. 5 is settled, not a reason to withhold it.

Worst triples in full:

| Layer | Sex | Worst triple | gamma |
|---|---|---|---|
| endo | male | J_rel \| J_up \| CMDN | 29.24 |
| endo | female | I_NaL \| I_pCa \| I_Ks | 26.48 |
| mid | male | I_NaL \| I_Kr \| I_Ks | 17.89 |
| mid | female | I_NaL \| I_Kr \| I_Ks | 18.17 |
| epi | male | I_NaL \| I_pCa \| I_Ks | 29.05 |
| epi | female | I_NaL \| I_Ks \| I_NaK | 25.64 |

Raw output: `results/sex_tables/layers/layer_{endo,mid,epi}.json`.
