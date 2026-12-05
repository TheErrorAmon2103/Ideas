# Your core idea is open for ion channels; most additions are not

**The student's own idea has two parts: decode channelopathy electrical recordings with AI, and pinpoint which channels, and where in the wall, behave differently in women and men. The part that asks which channels are recoverable at all, and whether that differs by sex, has no close prior work for ion channels (score 4). The AI decoder trained and tested separately by sex is a new combination of published parts (score 3).** The methods themselves are published: SVD-based identifiability of conductances ([Jæger, Wall & Tveito 2019](https://doi.org/10.1063/1.5087629)), deep-learning estimation of ion-channel conductances from 12-lead ECGs by inverting a physical simulator ([Nishikimi et al. 2026, PLOS Digit Health 5(8):e0001624](https://doi.org/10.1371/journal.pdig.0001624)) and the train-on-one-sex/test-on-the-other design ([Fogli Iseppe et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8316283/)). The only sex-split identifiability study found is for blood-flow (haemodynamic) parameters, not ion channels ([Lakshmikanthan et al. 2026](https://doi.org/10.64898/2026.09.17.752488)); it is cited as a design precedent, not as overlap with the student's idea. The other four items scored below were **not the student's ideas**. One is a validation step Claude proposed (testing on the FDA dofetilide trial ECGs). Three are by-products of Claude's simulations: a numerical bug, female mid-wall repolarisation failure and a flat T wave. They are scored only so the student knows which of them could go in a paper and how to frame them. Project 05's novelty is modest (3), and its measured gain is inside the seed-to-seed noise. Coverage caveat throughout: Google Scholar blocked every automated search, so the manual checklist below must be run before any "first" claim.

## Novelty scores: the student's ideas first, then additions

The scale below is used for every verdict in this report. It scores *the claim as it would be written in a paper*, not the quality of the work.

| Score | Meaning |
|---|---|
| **5** | No close prior work found; the question itself appears unasked |
| **4** | Substantively new, but a close methodological or topical neighbour exists and must be cited |
| **3** | New combination of published parts; each ingredient exists, the join does not |
| **2** | Mostly published or incremental; a published paper already supports the qualitative claim |
| **1** | Already published; frame as confirmation or as a limitation note |

### The student's own ideas

| Idea | Score | One-line reason | Closest prior paper |
|---|:--:|---|---|
| **A1** Which ion-channel conductances can be recovered from the heart's electrical activity, and where in the wall, in women vs men (formal identifiability, per sex) | **4** | Not found for ion channels. Conductance identifiability exists only sex-agnostic; sex-split identifiability exists only for haemodynamics | [Jæger et al. 2019](https://doi.org/10.1063/1.5087629) (method, sex-agnostic); [Lakshmikanthan et al. 2026, bioRxiv](https://doi.org/10.64898/2026.09.17.752488) (same design, blood-flow parameters) |
| **A2** AI that decodes ECGs into channel conductances, trained on male-only, female-only and pooled models and tested across sexes | **3** | ECG→conductance networks, sex-specific heart models and cross-sex transfer tests all exist separately; nobody has combined them | [Nishikimi et al. 2026, PLOS Digit Health 5(8):e0001624](https://doi.org/10.1371/journal.pdig.0001624) (sex-blind); [Fogli Iseppe et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8316283/) (transfer design, not ECG); [Qian et al. 2025](https://doi.org/10.1038/s44161-025-00650-0) (pooled estimator already finds lower I_Kr+I_Ks in women) |
| **B** Project 05: Poincaré-image features combined with a 1D ResNet for arrhythmia classification (the student's backlog idea; the per-beat image design and inter-patient evaluation were added during implementation) | **3** | Poincaré-image CNNs and image+waveform fusion exist; per-beat images fused with a waveform network under the inter-patient split were not found. The measured gain is within the noise | [García-Isla, Mainardi & Corino, CinC 2021](https://re.public.polimi.it/retrieve/e0c31c12-af02-4599-e053-1705fe0aef77/Lupe_CinC_2021.pdf) (segment-level images, no waveform branch) |

### Primary-source verification, 5 Dec 2026

The five papers that could most damage A1 or A1b have now been read in full text rather than
summarised. All five confirm the claims. One wording in the README overstates a result and is
corrected below (Jaeger), and one new paper to read was surfaced in the process
(Solis-Lemus et al. 2026).

**Nishikimi et al. 2026 (PLOS Digit Health 5(8):e0001624) — full PDF searched.**
- Zero occurrences of: identifiability, unique/non-unique, ill-posed, confound, degeneracy.
- Zero occurrences of: sex, female, male, women, men, gender.
- **Their design is binary.** Table 1: every continuous parameter takes exactly two values
  (IKr "100% or 70%", Ito "100% or 60%", SERCA "100% or 80%", NCX "100% or 200%", ...). It is a
  full factorial over on/off perturbations, not a continuous sweep. The task is therefore closer to
  binary classification than parameter estimation, and **a binary design cannot reveal collinearity**,
  which is the core of identifiability. Their setup cannot answer the identifiability question even
  in principle — a structural property, not an oversight.
- Table 3 MAEs (proposed model, percentage points): IKr 0.06, IKs 0.14, Ito 0.40, IK1 0.07,
  INa 0.17, INaL 0.04, ICaL 0.16, NCX 0.17, SERCA 0.98, **MK 2.13**, GFib 0.20, GCross 0.05;
  LV 0.00, EX 99.87% acc, CELL 100% acc. Perturbation sizes differ 20–100 pp, so raw MAEs are not
  comparable across parameters. Normalised by perturbation: SERCA 4.90%, MK 4.26%, Ito 1.00%,
  IKs 0.35%, IKr 0.20%, INaL 0.04%.
- **Retracted:** the earlier idea of cross-checking these MAEs against this project's Cramér-Rao
  bounds. Different quantities, binary design, unequal perturbations. Do not use it.
- Quotable: Conclusion — "As a future challenge, it remains to verify whether our method works
  correctly with real ECGs." Limitations — on paired real ECG + parameter data, "our study does not
  handle this problem." Discussion — "suggests that each decoder ... can extract parameter-specific
  information" (an assertion from preliminary experiments, not an analysis).

**Sui et al. 2026 (Europace 28(6):euag133, CC BY) — full PDF searched. NOT a threat.**
- Zero occurrences of: identifiability, Fisher, Cramér-Rao, singular value, collinearity, inverse
  problem, recoverability, ill-posed.
- Their "channel-sensitivity analysis" is defined as "increasing one channel's inhibition fraction
  from its 5th to 95th empirical percentile **while holding others constant**, and comparing
  predicted changes in log(1 + risk)". That is one-at-a-time sensitivity of an *outcome* to a known
  input — the forward direction — and by construction cannot detect the parameter confounding that
  identifiability is about.
- They use closely comparable machinery (sex-specific 1D cable, pseudo-ECG, QTc / J-Tpeakc /
  Tpeak-Tend) and never invert it. **Same model, opposite question** — the cleanest available framing
  for the related-work section.
- Minor erosion of **A3** (Claude's proposed FDA validation): Sui validate simulated
  concentration-QTc against 24 h clinical ECG data including dofetilide. Different test (simulated
  vs clinical QTc, not inferred conductances), but the ground is partly occupied.

**Lakshmikanthan et al. 2026 (bioRxiv doi:10.64898/2026.09.17.752488) — full PDF searched. Confirms A1 at 4, does not reduce it.**
- The research note was right and an earlier grep of this PDF was wrong (the search pattern used a
  fixed-width context window, which misses terms that straddle line breaks in a two-column layout).
  The three-stage pipeline is exactly as described: Sobol global sensitivity (SALib, Saltelli
  sampling) → **Fisher Information Matrix** collinearity screening (F = JᵀWJ, W = diag(1/σᵢ²),
  Jacobian by finite differences reusing the Sobol evaluations, pairs with |C_ij| ≥ 0.8 called
  collinear) → **profile likelihood** (threshold log PL(θⱼ) ≥ log PL(θ̂ⱼ) − ½Δ_α, Δ_0.05 = 3.84)
  → Bayesian calibration with uniform priors.
- Run **separately for each sex**: 46 parameters → 25 (sensitivity) → 14 (FIM) → **10 in females,
  9 in males**. The Sobol and FIM stages selected the same parameters in both sexes because priors
  and output choices were identical; the split happened at the profile-likelihood stage, which is
  data-dependent. One parameter (A_m,ref,sw) was unidentifiable in males but identifiable in females.
- **So the design principle — "identifiability itself can differ between the sexes" — is already
  demonstrated in cardiac modelling, just not for ion channels.** That is why A1 is 4 and not 5.
  Their parameters are geometric and haemodynamic: reference wall areas, atrial and ventricular
  active stress, stressed blood volume, systemic resistance.
- **No ion-channel or membrane-electrophysiology content.** The only four incidental hits in the
  whole paper: ECG used solely to obtain heart rate; a bibliography entry; and "the contractility
  c_W is a lumped variable representing the intracellular calcium transient" — calcium appears as a
  single lumped scalar, not a current.
- **They do not flag the ion-channel extension as future work anywhere.** The adjacent cell is
  unoccupied and unclaimed.
- **The most useful sentences in the paper for this project** — an independent group stating the gap:
  - *"Sex-specific parameterization of reduced-order cardiovascular models is lacking."*
  - On Solís-Lemus et al.: *"the first study employing a sex-balanced cohort with a four-chamber
    electromechanical high-fidelity model in both healthy and diseased participants, **but it did
    not include sensitivity or identifiability analyses**."*
  - Conclusion: *"To our knowledge, this is the first reduced-order cardiovascular model to combine
    these elements, addressing the dual gap of sex imbalance and insufficient pre-calibration rigor
    in the existing literature."*
  That is the citation that does the work: the framing "the ion-channel counterpart of
  Lakshmikanthan's sex-separated identifiability design" is now supported by their own words, and
  the gap is asserted by someone other than us.
- Methodological lesson worth copying: all three stages were needed — no single analysis sufficed
  (46→25 by sensitivity, 25→14 by collinearity, 14→9/10 by unidentifiability surviving the
  collinearity screen). The FIM stage is free, because it reuses the Sobol model evaluations.

**Solís-Lemus et al. 2026 (PLOS Comput Biol 22(6):e1014325, open access) — full PDF searched. Not a competitor. A resource.**

Checked directly rather than relying on Lakshmikanthan's second-hand account, which was accurate.
- **Zero occurrences of: identifiability, Fisher, Cramér-Rao, collinearity, profile likelihood,
  singular value, condition number, inverse problem, ill-posed.** No sensitivity analysis of their
  own either (the only "sensitivity/GSA" hits are one bibliography entry for Strocchi 2023 and the
  unrelated use of "surrogate" for total activation time).
- **Zero ion-channel content.** No conductance, no APD, no repolarisation, no O'Hara, no ten
  Tusscher, no I_Kr. The single "action potential" mention is a passing remark that drug studies use
  "a generic action potential model". Their *electrophysiology* means **activation and conduction
  only** — they compute ventricular total activation time (TAT) and use it as a surrogate for QRS
  duration.
- **No ECG and no torso.** "Since the simulations do not include a torso, the comparison cannot be
  made directly with the QRS duration measured..." They validate TAT against recorded ECG QRS
  duration where available (r = 0.649, p < 0.005, n = 33 of 50) but produce no simulated ECG.

*Verdict.* They occupy the **depolarisation and anatomy** half of "sex matters in cardiac
simulation"; this project occupies the **repolarisation and ion-channel** half. The two do not
overlap at any point. **A1 and A1b are both unaffected.**

*Why this paper is worth more to the project than it costs.*

1. **A public sex-balanced 50-heart cohort, free, with an explicit invitation to reuse.**
   Zenodo **doi:10.5281/zenodo.17048090**, code included. Fifty patient-specific four-chamber
   models from clinical CT, sex-balanced, 26 controls and 24 heart failure, mean 2.6 × 10⁶ elements
   per mesh. FDA co-author (Pathmanathan), and stated purpose: "the sex-balanced 50 patient cohort
   provided here, intended for re-use in variety of future device or drug ISCTs".
   This is the obvious step after the 1D transmural strand: 1D strand → real 3D geometry → torso →
   real ECG. Step 2 now exists, for free, already sex-balanced.
   **Honest caveat:** 2.6 M elements with ORd is far beyond this project's current compute. The 1D
   strand already costs ~20 min per beat. A four-chamber ORd run needs a GPU cluster. This is a
   2027 asset, not a January one, and it is part of what makes the simulation-speed task worth doing.
2. **The related-work paragraph is now complete and every piece of it is verified from full text.**
   Solís-Lemus: sex-specific anatomy → conduction, no ion channels, no identifiability.
   Lakshmikanthan: sex-split identifiability, haemodynamic parameters, no ion channels.
   Nishikimi: ECG → conductance decoding, no sex, no identifiability.
   Jæger: conductance identifiability, single cell, no sex, no ECG.
   **Sex-specific ion-channel identifiability from an ECG sits in the gap between all four.**
3. **A calibration-gap sentence from an FDA-co-authored paper**, one step from identifiability:
   *"real-world patient-specific predictions would require calibration of tissue properties
   (contractility, stiffness, conduction velocity) to observed clinical metrics."*
4. **Nearest existing work on the mechanics side of prediction 4.** They do report sex differences
   in mechanics (LV volume change significantly larger in males, used as a stiffness surrogate), but
   with no calcium-handling parameters and no identifiability analysis. Prediction 4 stays
   unoccupied; this is the paper to cite as the closest mechanical precedent.

**Superseded note (now checked, see above): Solís-Lemus et al. 2026**, *"Assessing the
importance of sex and disease-specific anatomy in electrophysiology and mechanical simulations with
a newly developed public virtual cohort of four-chamber heart models"*, PLOS Comput Biol
22(6):e1014325, doi:10.1371/journal.pcbi.1014325. Sex-balanced, four-chamber,
**electrophysiology** — the closest thing yet to this project's forward model. Lakshmikanthan state
it contains no sensitivity or identifiability analysis, which if true leaves A1 intact, but that is
second-hand and must be checked directly. Open access. **Read this next.**

**Jæger, Wall & Tveito 2019 (Chaos 29:073102, CC BY) — full PDF searched. A1b stays clean; one claim needs rewording.**

*Scope.* Single cell only. Epicardial versions of ten Tusscher 2004, Grandi 2010 and O'Hara 2011.
- **Zero occurrences of: sex, female, male, gender, women.** A1 is untouched.
- **No ECG of any kind, and no tissue simulation of their own.** Every hit for
  electrocardiogram / tissue / monodomain / bidomain / propagation is either general framing in the
  abstract ("cells and tissue in the heart") or a bibliography entry. **A1b — Fisher/SVD
  identifiability of individual conductances from a (pseudo-)ECG — remains unoccupied at 4/5.**

*What their method actually is, and how it differs from this project's.* Their matrix A has one
column per ionic current, sampled every Δt = 0.1 ms. Because the perturbation δg enters the total
membrane current linearly (I_T = Σ g_i o_i (v − v_i)), the SVD of that current matrix linearises the
problem; small singular values mark null-space directions in which conductances can be changed
without moving the AP. They then define an **identifiability index** k(e) = ‖e − P_S e‖ ∈ [0, 1],
where S is spanned by singular vectors whose perturbation leaves a 5-biomarker AP distance
H(ε, v_i) below δ = 0.25 for all ε ∈ [−0.5, 0.5]. **There is no noise model anywhere in the paper**
(zero hits for noise, measurement error, practical identifiability) and no Cramér-Rao bound. So
their criterion is "can a ±50% perturbation hide inside five AP biomarkers", and this project's is
"what SD does a 1 mV-noise full waveform permit". Related but not the same quantity.

*Their O'Hara epicardial result.* High identifiability index (> 0.91): **I_Na and I_Kr only**.
Low (< 0.2): I_NaK, I_NaCa, I_K1, I_bK, I_NaL, I_Ks, I_bNa, I_bCa, I_pCa. Perturbations along
σ₄…σ₁₃ gave "nearly indistinguishable changes in the computed AP". Singular values span
0.0001–0.01 up to 300–400, i.e. condition number of order 10⁶.

*Cross-check against `results/cell_identifiability.json` (male, Cramér-Rao SD of log g, lower is
better): I_Kr 0.0055 · I_to 0.0184 · I_CaL 0.0224 · I_K1 0.0276 · J_up 0.0292 · I_NaCa 0.0426 ·
I_NaK 0.0549 · I_Kb 0.0594 · I_NaL 0.0837 · I_Ks 0.1105 · J_rel 0.2265 · CMDN 0.2635.*
- **The orderings largely agree, which is independent validation of this pipeline.** I_Kr is the
  best-identified current in both analyses. I_Ks, I_NaL, I_Kb and I_NaK are all in Jæger's "low"
  group and all in the bottom half here. Two methods with different matrices, different criteria and
  no shared code put the same currents at the same ends.
- **One disagreement to investigate:** I_K1. Jæger call it unidentifiable (< 0.2); here it is
  4th-best (0.0276). Candidate explanation: I_K1 shapes late repolarisation and the resting
  potential, which the full 0–600 ms waveform sees and a five-APD-biomarker distance largely does
  not. Testable.
- **I_Na is absent from this project's 12 parameters** and is Jæger's single most identifiable
  current in all three models. The reason is defensible — the AP feature grid is 2 ms from the
  stimulus and cannot resolve the upstroke, and the ECG feature vector excludes the QRS because
  conduction is not among the inferred parameters — but **a reviewer who knows this paper will ask
  immediately, so the exclusion must be stated as a choice, with the reason, not left implicit.**

*The claim that needs rewording.* "All 12 conductances are locally identifiable in both sexes" is
true of this project's observation model and misleading without it, because Jæger show most ORd
currents are *not* recoverable from biomarker-level observation of one epicardial cell. The
observation models differ by orders of magnitude in information content: they use 5 biomarkers of
1 cell with ±50% perturbations; this project uses 900 voltage samples (3 layers × 300 points at
2 ms) at 1 mV noise with a ±10% step. Correct phrasing: *"under full-waveform observation of all
three wall layers at 1 mV noise, all 12 are locally identifiable, with precision spanning a 48-fold
range"*, citing Jæger for the contrast. That converts the obvious objection into a cited result.
`run_cell_identifiability.py`'s own docstring already frames this correctly ("Upper bound on what
any ECG could reveal") — the README and abstract must match it.

*Three things to take from this paper.*
1. **A better-communicated metric, and a clean framing for the abstract.** Their identifiability
   index is bounded on [0, 1], unlike a Cramér-Rao SD. Computing *Jæger's index separately for the
   male and female ORd parameterisations* is an exact, citable, apples-to-apples extension of their
   paper, and is a one-sentence description of this project's A1.
2. **Varied pacing improves identifiability.** Their SVD reproduces Ref. 15's finding that a random
   stimulation protocol raises the identifiability of several currents in all three models. This is
   a cheap, concrete lever for the stage where loss is expected (AP → ECG): vary the cycle length
   instead of pacing at a fixed 1000 ms. Try it before concluding the ECG cannot see a conductance.
3. **Identifiability depends on the observation time step**, which they tabulate (Tables I–III).
   This project samples at 2 ms; a clinical ECG at 1000 Hz is 1 ms. Worth a cheap sensitivity check,
   and worth knowing the dependence is real rather than assuming 2 ms is harmless.
4. Drugs change identifiability (their Sec. III C) — directly relevant to pre-registered prediction
   3, where G_Kr is to be inferred across dofetilide concentrations. Identifiability at baseline
   does not guarantee identifiability under block.

### Score revision, 5 Dec 2026

No new searching was done; these reflect what was already in the research notes plus one
simulation result. **A1 is unchanged because no new evidence arrived, not because it was
re-confirmed** — the manual Google Scholar checklist below is still unrun and remains the thing
most likely to move these numbers.

- **A1b (new, 4/5): ECG-level identifiability of individual conductances has never been computed,
  with or without sex.** The research notes state that no work computes a Fisher matrix or SVD for
  individual ventricular conductances from a (pseudo-)ECG. Every ECG-to-model pipeline (Camps 2025,
  Malik 2026, Qian 2025) reduces to APD gradients or low-dimensional repolarisation parameters
  instead — working around the ill-posedness rather than measuring it. This is a **second,
  independent claim**: it survives even if the sex angle is scooped, and finding 4 is already its
  upper-bound half.
- **A1 (4/5, hardened):** Nishikimi et al. 2026 verified as having no sex variable (anatomy enters
  only as an LV sphericity index), no real-ECG validation and no identifiability analysis — the last
  two stated by its own authors as limitations. Its reported errors also spread 16-fold across
  channels (I_Kr 0.06 → SERCA 0.98), reported as accuracy, never asked about. That is this project's
  question sitting unremarked in someone else's results table.
- **A5 (2/5, weakened):** the female LQT2 2:1 repolarisation failure does **not** survive electrotonic
  coupling in a 1D strand (4 beats, both sexes, every cell repolarises after the first). Now a
  single-cell-only observation, and a caveat rather than a finding.
- **Unscored candidate — skeletal muscle / EMG identifiability.** Forward fibre models exist
  (Cannon); no inverse or identifiability work found. See `sex-differences-landscape.md`. Needs a
  manual search before it counts as anything.

### Added during the work: Claude's proposals and simulation by-products

| Item | Origin | Score | One-line reason | Closest prior paper |
|---|---|:--:|---|---|
| **A3** Validate the decoder on the FDA dofetilide trial ECGs (does inferred I_Kr fall with dose?), by sex | Claude's proposal (validation step) | **3** | ECG→hERG-block regression on the same trial and a sex-stratified re-analysis exist; a multi-conductance simulation-trained decoder on it does not | [Burattini et al. 2021](https://doi.org/10.1016/j.jelectrocard.2021.10.005); [Holmes et al. 2025](https://doi.org/10.1016/j.jmccpl.2025.100479) |
| **A4** Time-step calcium blow-up in propagated ORd mid-wall cells (fixed at dt = 0.001 ms) | Bug found while building the simulator | **2** | ORd calcium already documented as needing 0.001 ms substeps; the neighbour-excited-only failure is undocumented. Report to myokit, not a paper claim | [Elshrif & Cherry 2014](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0084401) |
| **A5** Female mid-wall cells fail to repolarise every other beat (2:1) with I_Kr halved | Simulation output | **2** | Greater female EAD risk with I_Kr loss is established; the 2:1 pattern is unreported. Update: in the coupled 1D strand it disappears after the first beat (tissue coupling rescues it), so this is now a single-cell-only observation | [Doherty et al. 2025](https://doi.org/10.1152/ajpheart.00792.2024); [Peirlinck et al. 2021](https://www.frontiersin.org/articles/10.3389/fphys.2021.708435/full) |
| **A6** Near-flat male T wave in a single transmural strip with the Peirlinck sex table | Simulation output | **1** | Already reported for sex-specific strands; Peirlinck worked around it with a different layer arrangement | [Yang & Clancy 2012](https://www.frontiersin.org/articles/10.3389/fphys.2012.00360/full) |

No item scores 5. In a field this crowded, a 5 usually means the search missed something.

## Google Scholar checklist to run by hand before claiming "first"

Every automated search was blocked by Google Scholar, so this pass is the main remaining gap. Run each line at [scholar.google.com](https://scholar.google.com) exactly as written (quotes included). For each one, log the date, the number of hits, and any paper that could overlap. Then repeat the most relevant lines with **"Since 2024"** set in the left sidebar to catch recent work. Open anything that looks close and check: does it compare **women vs men**, does it concern **ion channels**, and does it ask whether channels can be **recovered** from recordings, not just how sensitive an outcome is?

**Idea A1: which channels are recoverable, by sex**
1. `"identifiability" "ion channel" "sex-specific"`
2. `"identifiability" "female" "male" "O'Hara-Rudy"`
3. `"identifiability" "female" "male" "ToR-ORd"`
4. `"parameter identifiability" "sex differences" cardiomyocyte`
5. `"Fisher information" "action potential" "sex-specific"`
6. `"practical identifiability" cardiac electrophysiology women men`
7. `"sensitivity analysis" "sex-specific" ventricular conductances identifiability`
8. `allintitle: identifiability sex cardiac`
9. `allintitle: identifiability ion channel conductances`

**Idea A2: AI decoding ECGs into channels, by sex, including where in the wall**
10. `"ion channel conductances" "electrocardiogram" "deep learning" "sex-specific"`
11. `"inverse" "conductances" "electrocardiogram" "female" "male" simulation`
12. `"digital twin" "sex-specific" ECG "ion channel"`
13. `"cross-sex" "machine learning" cardiac simulation`
14. `"channelopathy" "sex differences" "deep learning" ECG`
15. `"long QT" "sex-specific" "in silico" inverse`
16. `"transmural" "ion channel" ECG inference sex`
17. `"repolarization gradients" "sex-specific" ECG inference`

**Citation chasing:** open each paper, click *Cited by*, tick *Search within citing articles*, and search the words given.
18. Peirlinck 2021 "Sex differences in drug-induced arrhythmogenesis": `identifiability`, then `inverse`, then `ECG`
19. Yang & Clancy 2012 "In silico prediction of sex-based differences...": `identifiability`, then `machine learning`
20. Doherty 2025 (AJP-Heart): `inverse`, then `identifiability`
21. Nishikimi 2026 (PLOS Digit Health, doi:10.1371/journal.pdig.0001624): `sex`
22. Jæger, Wall & Tveito 2019 (Chaos): `sex`, then `female`
23. Lakshmikanthan 2026 (bioRxiv): `ion channel`
24. Fogli Iseppe 2021 (Clin Pharmacol Ther): `ECG`, then `inverse`

**Project 05**
25. `"Poincaré" "beat-by-beat" CNN "MIT-BIH"`
26. `"Poincaré image" "convolutional neural network" arrhythmia`
27. `"Lorenz plot" "deep learning" "beat classification"`
28. `"Poincaré" "inter-patient" "MIT-BIH"`
29. `"RR scatter plot" ResNet arrhythmia`
30. García-Isla 2021 (CinC) → *Cited by* → search within `CNN`, then `beat`

**Must-read full texts** (each could change a score): Sui et al. 2026 *Europace* (doi:10.1093/europace/euag133); Zhu et al. 2026 *AJP-Heart*, "Inclusive computational models of the heart: sex as a biological variable" (doi:10.1152/ajpheart.00502.2026); Qian et al. 2025 *Nat Cardiovasc Res*; Malik et al. 2026 *PLoS Comput Biol*; García-Isla's 2022 PhD thesis (Politecnico di Milano).

## A1 scores highest because nobody has asked whether identifiability itself is sexed

The method is old news and must be cited as such. **Jæger, Wall & Tveito built their analysis on "the singular value decomposition of a matrix consisting of the individual ionic currents," where "small singular values of this matrix signify lack of parameter uniqueness," explicitly to "quantify the identifiability of the maximum conductance[s]"** ([Chaos 29, 2019](https://doi.org/10.1063/1.5087629)). [Sher et al. 2013](https://www.cs.ox.ac.uk/publications/publication5397-abstract.html) introduced "a new singular value decomposition based algorithm for determining parameter identifiability in cardiac models," applied to ten Tusscher I_K1 and Mahajan I_CaL kinetics. [Sarkar & Sobie 2010](https://doi.org/10.1371/journal.pcbi.1000914) reached the student's headline result from the regression side a decade and a half ago — **"most ionic conductances could be specified with precision (R² > 0.77 for 12 out of 16 parameters)"** — using the invertibility of an output-by-conductance regression matrix. [Shotwell & Gray 2016](https://doi.org/10.1007/s13253-016-0244-7) added D-optimal design across voltage-clamp, single-cell and propagation protocols; [Lei et al. 2022](https://doi.org/10.1101/2022.11.01.514669) designed protocols "to better identify cell-specific maximum conductance values for each major current type." Every one of these is sex-agnostic.

What overlaps on the sex axis is sensitivity, not identifiability, and the distinction is the whole contribution. [Doherty et al. 2025](https://doi.org/10.1152/ajpheart.00792.2024) ran sex-specific ToR-ORd populations and "using logistic regression analysis, we identified key ionic predictors of EAD susceptibility," finding G_CaL and G_NCX positive and G_Kr negative predictors "across both sexes." [Sui et al. 2026](https://doi.org/10.1093/europace/euag133) built male and female 1D cables with pseudo-ECG and analysed drivers "using regression and channel-sensitivity analysis." Both answer *which conductances move the outcome*. The student answers *which conductances can be recovered from the observation*. A sensitivity coefficient can be large while the parameter is unidentifiable because another conductance produces a collinear response — which is precisely what a FIM condition number of **476 in male versus 228 in female models** quantifies and a regression predictor ranking cannot.

The one paper that does what the student does, in a different organ system, is the honest anchor. **Lakshmikanthan, Plappert, Shen & Oomen "calibrated a closed-loop reduced order model of the heart and circulation separately for healthy female and male populations" using "global sensitivity analysis (Sobol's method), collinearity screening (Fisher information matrix), and profile-likelihood identifiability analysis," and found sex-dependent identifiable subsets — "ten for women and 9 for men"** ([bioRxiv 2026](https://doi.org/10.64898/2026.09.17.752488)). That is the template: sex-separated formal identifiability producing sex-dependent identifiable sets. The student's work is its ion-channel counterpart, and framing it that way converts a potential "this has been done" objection into a citation that legitimises the design. Europe PMC queries combining collinearity, identifiability and cardiac returned only haemodynamic models and this preprint, and no cardiac AP paper using Brun-style collinearity indices for conductances was found at all.

Honest framing for A1: *"Local identifiability analysis of AP-model conductances is established (Jæger 2019; Sher 2013; Sarkar & Sobie 2010), and sex-stratified ionic sensitivity analysis is established (Doherty 2025; Sui 2026), but the two have not been combined. Following the sex-separated FIM-plus-profile-likelihood design of Lakshmikanthan et al. (2026) in a haemodynamic model, we ask for the first time whether ventricular conductance identifiability is itself sex-dependent."* Do not claim the method, the condition number, or the finding that all 12 conductances are recoverable from multi-cell-type APs — that last is consistent with Sarkar & Sobie's 12-of-16 and should be presented as a replication that explains *why* three cell types suffice where Jæger showed a single AP does not.

## A2 and A3 are ports of established designs into an unoccupied cell of the grid

The ECG→conductance inverse itself is published and strong, and the student must cite it first in any abstract. **Nishikimi et al. trained a shared five-layer 1D-CNN encoder with one fully-connected decoder per parameter on 30,720 synthetic 12-lead ECGs from the UT-Heart simulator (18,432 train / 6,144 validation / 6,144 test), recovering 15 parameters with mean absolute errors of 0.06 for I_Kr, 0.04 for late I_Na, 0.07 for I_K1, 0.14 for I_Ks, 0.40 for I_to and 0.98 for SERCA**, plus 99.87% accuracy on activation pattern ([PLOS Digit Health 2026;5(8):e0001624, PMC13450791](https://pmc.ncbi.nlm.nih.gov/articles/PMC13450791/)). On the conflict between notes: this paper is **verified**. One note could not locate "Nishikimi 2026" by web search and flagged it as possibly mis-cited; two other notes and the earlier channelopathy report independently retrieved and quoted the PMC full text, including Table 3. Treat the "not found" as a search miss caused by the Scholar block, and cite the PMC record. Critically, Nishikimi has **no sex variable anywhere** — the anatomy enters as a single LV sphericity index — and reports neither real-ECG validation nor an identifiability analysis, both stated as limitations. That is the gap A1 and A2 occupy together.

The nearest sex-aware work splits cleanly into three non-overlapping pieces. **Qian et al. built 3,461 cardiac digital twins from UK Biobank participants with Gaussian-process emulators and bisection calibration, and reported that the female QT phenotype is "reflected in the ion channel level by a drop in GKrKs conductance by 18% in females (0.151 ± 0.04 versus 0.178 ± 0.04, P = 2×10⁻¹²⁰)"** ([Nat Cardiovasc Res 2025;4:624–636, PMC12084159](https://pmc.ncbi.nlm.nih.gov/articles/PMC12084159/)) — but with a single sex-agnostic pipeline in which sex is only a grouping variable, no sex-split training and no transfer test. Note the arithmetic if quoting: 0.151 versus 0.178 is a ~15% drop relative to the male value; the paper's 18% is relative to the female value. **Camps, Holmes et al. put a sex-specific ToR-ORd forward model inside an SMC-ABC inverse**, with female-versus-male endocardial scaling factors of G_pCa 1.6, G_Kr 0.79, G_Ks 0.83, G_K1 0.86, G_NaCa 1.15, CMDN_max 1.21, inferring conduction speeds and APD gradients (not conductances) in **three subjects (two female, one male) at ~36 hours each** ([CinC 2025, paper 164](https://cinc.org/archives/2025/pdf/CinC2025-164.pdf)). And the transfer matrix the student plans already exists twice, on cellular inputs: **Fogli Iseppe et al. report female-on-female F1 0.9492, male-on-male 0.9148, male-applied-to-female 0.7693 (12 false negatives), and male-retrained-on-female 0.8980**, concluding that sex-specific classifiers "identify distinct and not interchangeable sets of optimal features" ([Clin Pharmacol Ther 2021;110:380–391, PMC8316283](https://pmc.ncbi.nlm.nih.gov/articles/PMC8316283/)); **Bai et al. got male→female AUC 0.8363 and female→male 0.8571 against ~0.87 same-sex** in atrial populations ([PLoS Comput Biol 2025;21:e1013154, PMC12510667](https://pmc.ncbi.nlm.nih.gov/articles/PMC12510667/)). Both use AP and Ca-transient biomarkers, not ECGs, and output a risk class, not a conductance vector.

So A2's verdict is a clean 3: two of the three pairwise combinations are published, the triple is not. The honest framing is a *port*, stated as such — transporting Fogli Iseppe's male/female/pooled/retrained design from cellular biomarkers to (pseudo-)ECG inputs and from a binary label to a continuous conductance vector. The reviewer question to pre-empt is sharp and predictable: *if a pooled estimator already recovers the sex difference (Qian), why split?* The defensible answer is that a pooled estimator can recover a group-mean difference while remaining biased per subject, which is exactly what a transfer matrix exposes — and the published transfer penalties are large and asymmetric, suggesting the ECG case will land somewhere between Bai's mild ~0.03 AUC penalty and Fogli Iseppe's 0.18 F1 collapse.

A3 is the same story on clinical data, with one dangerous near-miss. **Burattini et al. already produce a quantitative percent block of a named channel from ECGRDVQ ECGs**: a four-parameter regression on ERD30% and TS/A against a plasma-concentration-derived reference, test correlation **r = 0.67 (p < 10⁻⁸¹)** and estimation error **−11.5 ± 16.7%**, concluding it works "independently from concomitant blocks of other ions" ([J Electrocardiol 2021;69S:55–60](https://doi.org/10.1016/j.jelectrocard.2021.10.005)). **Vicente et al. already separate I_Kr block from late-I_Na block on exactly the ECGDMMLD dofetilide ± mexiletine/lidocaine design**, using J-Tpeak and Tpeak-Tend ([PLoS ONE 2016](https://doi.org/10.1371/journal.pone.0163619)). **Attia et al. already recover dofetilide plasma concentration from the raw waveform with a CNN at r = 0.85 versus 0.64 for a QTc linear model**, on the pooled 42-subject (21 F / 21 M) PhysioNet cohort ([PLoS ONE 2018](https://doi.org/10.1371/journal.pone.0201059)). And the sex-stratified clinical re-analysis is published: **Vicente et al. 2015 found sex differences in ECG biomarkers only with dofetilide — greater J-Tpeakc prolongation (p = 0.045) but lesser Tpeak-Tend prolongation (p = 0.006) and lesser T-wave amplitude decrease (p = 0.003) in women** ([J Electrocardiol 2015](https://doi.org/10.1016/j.jelectrocard.2015.08.004)), and Holmes et al. re-analysed ECGRDVQ placebo-matched and concentration-resolved by sex, predicting **54–78% greater dofetilide QTc prolongation in women** ([J Mol Cell Cardiol Plus 2025;13:100479](https://doi.org/10.1016/j.jmccpl.2025.100479)). Across a 325-paper citation graph of both Johannesen trials plus full-text acronym searches, nothing applies a simulation-trained multi-conductance inverse to these recordings. The defensible claims are therefore narrow and three in number: the inverse *direction* with a vector output rather than one block index; the falsification design (concentration-dependent fall in G_Kr only, flat non-target conductances, placebo-null, mexiletine/lidocaine arms as an orthogonal specificity test); and sex stratification of inferred conductances. Expect reviewers to raise identifiability immediately, because the digital-twin literature already flags that different conductance combinations give near-identical APs ([Coleman et al. preprint, arXiv:2506.22243](https://arxiv.org/pdf/2506.22243)) — which is why A1 should be published or at least written before A3.

## The three simulation observations rank lowest, and one is a bug report, not a finding

**A4 is a numerics artefact worth filing and not worth claiming.** myokit's own documentation warns that "using too large a step size can also cause a simulation to become unstable" and defaults `SimulationOpenCL` and `Simulation1d` to forward Euler at `step_size=0.005` ([myokit docs](https://myokit.readthedocs.io/en/stable/api_simulations/SimulationOpenCL.html)). Elshrif & Cherry ran ORd tissue at dt = 0.02 ms but needed operator splitting "with a smaller time step of 0.001 ms" for the calcium equations, with some variables "integrated semi-implicitly to extend the range of time steps for which the method was stable" ([PLoS One 2014;9:e84401](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0084401)) — that is the same 0.001 ms figure the student converged on, reached for the same subsystem. There is also a code-level mechanism available: myokit's `ohara-2011.mmt` floors the RyR release time constant at 0.001 ms (`tau = if(value < 0.001 [ms], 0.001 [ms], value)`), and forward Euler on a relaxation ODE is unstable for dt > 2τ, giving a 0.002 ms limit that sits exactly between the student's stable 0.001 ms and failing 0.0025 ms ([myokit models](https://raw.githubusercontent.com/myokit/models/main/c/ohara-2011.mmt)). Independent confirmation that others hit this: **MonoAlg3D raised the same floor to 0.005 ms and integrates J_rel exponentially** (`Jrelnp=Jrel_inf-(Jrel_inf-Jrelnp)*exp(-dt/tau_rel)`) with no comment explaining why ([MonoAlg3D_C](https://github.com/rsachetto/MonoAlg3D_C/blob/master/src/models_library/Ohara_Rudy/Ohara_Rudy_2011.c)). Searches of myokit's issue tracker found nothing on this, so a reproducible issue recommending dt ≤ 0.001 ms or exponential J_rel integration for ORd in tissue is a real contribution to the tool ecosystem — just not a paper claim. Arithmetic caution: the floor is only reached at extreme JSR depletion (τ < 0.0025 ms needs Ca_jsr below roughly 6.5×10⁻⁶ mM), so it amplifies a runaway rather than starting one, and the fact that failure persists with Rush-Larsen points at another stiff path (cass/J_diff, CaMKII-dependent fluxes, I_CaL inactivation).

**A5's physiology is published; its specific pattern and its tissue test are not.** Doherty et al. report that **I_Kr loss-of-function produced EADs in 65.8% of female versus 22.8% of male models**, with "all female models ... consistently longer action potentials and more prone to EADs," attributing it to higher G_NCX and lower G_Kr ([AJP-Heart 2025](https://doi.org/10.1152/ajpheart.00792.2024)). Peirlinck et al. localised this to the midwall cell specifically: across drug-block sampling they "recorded 760 and 4,450 abnormalities for the male and female midwall cell, respectively," where an abnormality is dV/dt above 0.1 mV/ms during repolarisation or failure to drop below −40 mV, and found the critical dofetilide concentration about **seven times lower in women** ([Front Physiol 2021;12:708435](https://www.frontiersin.org/articles/10.3389/fphys.2021.708435/full)). Yang et al. extended it to tissue with hERG block and sympathetic stimulation ([J Physiol 2017](https://europepmc.org/search?query=DOI%3A10.1113%2Fjp273142)). The student's 2:1 alternation at 1 Hz is plausibly an instance of Peirlinck's "failure to drop below −40 mV" class, counted but never described as a beat pattern. The CVODES confirmation is the right move and settles the A4 confound — say so explicitly in writing, because a reviewer who reads A4 will otherwise suspect A5. The genuinely open question is the coupling test: **Yang & Clancy's 360-cell strand contained no M cells** and they observed that "electrotonic coupling in the tissue is sufficiently strong to damp large repolarization differences" ([Front Physiol 2012](https://www.frontiersin.org/articles/10.3389/fphys.2012.00360/full)), while Sui et al.'s cables report repolarisation failure as an event class without stating layer composition ([Europace 2026](https://doi.org/10.1093/europace/euag133)). A multi-beat transmural test of whether coupling abolishes female M-cell 2:1 failure under the Peirlinck table is unreported and is where the in-progress work should go.

**A6 is already in the literature, twice.** Yang & Clancy state plainly that "the T-wave ... for both male and females is inverted and poorly pronounced" in their sex-specific ORd strand, and attribute it to electrotonic damping ([Front Physiol 2012](https://www.frontiersin.org/articles/10.3389/fphys.2012.00360/full)). Peirlinck's own paper reveals the mechanism in its APD table — **male endo 233 ms versus epi 221 ms, a 12 ms gradient** — and works around it by declaring that "this 20% endocardial, 30% midwall, 50% epicardial tissue arrangement ensures positive T-waves to simulate a healthy baseline electrocardiogram" ([Front Physiol 2021](https://www.frontiersin.org/articles/10.3389/fphys.2021.708435/full)). The experimental literature agrees that transmural gradients are small in intact hearts: **subepicardial ARIs were shorter than subendocardial "in the LV wedge preparation but not in the intact heart,"** so wedge results "should be extrapolated to the intact human heart with caution" ([Boukens et al. 2017](https://europepmc.org/search?query=DOI%3A10.14814%2Fphy2.13251)), and Tp-e "does not reflect transmural dispersion" ([Opthof et al. 2007](https://europepmc.org/search?query=DOI%3A10.1016%2Fj.hrthm.2006.11.022)), with Glukhov's human M-cell-like islands keeping the other side alive ([Circ Res 2010](https://europepmc.org/search?query=DOI%3A10.1161%2Fcircresaha.109.204891)). Write A6 as a methods limitation that confirms Yang & Clancy and motivates apico-basal gradients or the 3D layer arrangement, not as a finding.

On the APD discrepancy: the student's male epi APD90 of **231 ms against Peirlinck's published 221 ms** most likely reflects the base model, not an error. Peirlinck used ORd "with a minor modification" — the ten Tusscher I_Na as adapted by Priest et al. 2016 — so the student's unmodified ORd I_Na changes the upstroke, the I_CaL/J_rel timing and hence APD; pacing history (number of pre-paced beats to steady state), the explicit Δt of 0.005 ms used in Peirlinck versus the student's 0.001 ms, and the APD90 extraction convention all contribute. One correction to a note's inference: a 10 ms *longer* epi APD does not widen the gradient. If the student's endo value sits near Peirlinck's 233 ms, the endo–epi difference collapses from 12 ms to roughly **2 ms**, making the flat-T-wave problem more severe in the student's strand than in Peirlinck's own numbers — which strengthens A6 as a limitation and weakens any attempt to blame the flat T wave on implementation. Report both the student's endo and epi values side by side with Peirlinck's, and name the I_Na substitution as the leading candidate explanation.

## Project 05's novelty is real but its measured effect is not yet

The closest precedent is from Politecnico di Milano and must be cited in the first paragraph of any related-work section. **García-Isla, Mainardi & Corino split the ECG into 30-beat segments with 50% overlap, binarised RR and dRR Poincaré Images on absolute-millisecond axes with 40 ms bins, and fed them to a 25-layer 2D CNN to flag segments containing atrial or ventricular beats, reaching patient-wise median accuracy 97.90%, sensitivity 96.03% and PPV 91.91% on SVDB and LTSTDB** ([CinC 2021, paper 249](https://re.public.polimi.it/retrieve/e0c31c12-af02-4599-e053-1705fe0aef77/Lupe_CinC_2021.pdf)). The differences are exactly the student's design choices: labels are per segment ("contains at least one A/V beat"), there are no AAMI classes and no S-versus-V separation, no per-record normalisation, no waveform branch and no MIT-BIH. Their own future work proposes coupling the segment detector "with an already existing automatic beat classifier" — so the pairing is a published *idea*, and the student should acknowledge that rather than let a reviewer find it. The representation originates in their [IEEE JBHI 2021 paper](https://doi.org/10.1109/jbhi.2020.3012339), and their per-beat detector uses a random forest on 185 handcrafted features with no images and no CNN ([Front Physiol 2021](https://www.frontiersin.org/articles/10.3389/fphys.2021.678558/full)).

Everything else in the Poincaré-image literature is multi-beat and single-label: 10 or 60 RR with a residual CNN ([Jeong et al., CHILECON 2021](https://ieeexplore.ieee.org/document/9703049)), 85 beats at 32×32 with step 9 ([Yao et al., BMC Prim Care 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11265054)) following Kisohara's finding that **85 beats is optimal for 32×32 images** ([Biomed Eng Online 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7298777/)), 600 RR ([Hayano et al., SPIE 2019](https://ui.adsabs.harvard.edu/abs/2019SPIE11050E..1OH/abstract)), and whole-Holter scatter plots classified by a token-selection ViT at 97.09% ([Wu et al., Digital Health 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12603004/)). On the fusion side, image-plus-waveform models are common but the images are transforms of the *waveform* — Gramian angular fields, recurrence plots, Markov transition fields ([Ahmad et al., IEEE Access 2021](https://arxiv.org/html/2107.09869v1)) — never RR return maps. A Europe PMC title/abstract query crossing Poincaré/Lorenz/scattergram with beat classification or MIT-BIH and CNN/deep learning returned **exactly one hit**, an AF paper. So the beat-anchored sliding window, the two-channel context-plus-own-point encoding, the median-RR axis normalisation and the DS1/DS2 AAMI evaluation are, as far as these searches reach, unoccupied — a legitimate 3, best phrased as *"the first per-beat local Poincaré image representation for inter-patient AAMI beat classification, and its fusion with a waveform CNN,"* with García-Isla named as segment-level, binary and RR-only in the same breath.

The problem is the number, not the idea. Published DS1→DS2 results imply far higher macro-F1: Garcia et al. 2017 (N Se 94.0/+P 98.0, S 62.0/53.0, V 87.3/59.4) and Lin & Yang 2014 (N 91.0/99.0, S 81.0/31.0, V 86.0/73.0) convert to roughly **0.73–0.75 three-class macro-F1, or about 0.55–0.56 four-class with F ≈ 0** ([Table III, Mousavi & Afghah, arXiv:1812.07421](https://arxiv.org/pdf/1812.07421)). The student's **0.489 ± 0.032 fusion and 0.476 ± 0.033 ResNet therefore sit roughly 0.06–0.10 below simple feature-based baselines**, which points at an under-tuned backbone — RR normalisation, class weighting, lead choice — rather than a representation failure. And the fusion gain of **+0.013 against a seed SD of ~0.032 over three seeds is not an effect**; a reviewer will say the 2D branch is a learned re-encoding of the RR intervals the fusion head already receives, and the current evidence cannot refute that. Separately, the earlier project-05 analysis established that **DS2 contains zero female F beats and 83.7% of female DS2 S beats come from record 232 alone**, so no sex-stratified extension of this result is measurable on MIT-BIH without external data.

## Related-work outlines: build each around the paper you are most at risk from

For project 36, structure the review so that the three papers most likely to be mistaken for the contribution (Qian, Nishikimi, Lakshmikanthan) appear early and are explicitly distinguished.

| Project 36 subsection | Papers |
|---|---|
| 1. Sex differences in human ventricular electrophysiology and their model encodings | Yang & Clancy 2012; Peirlinck et al. 2021; Holmes et al. 2025; Camps/Holmes CinC 2025 (scaling table); Gaborit et al. 2010 (expression data, verify) |
| 2. Sex-specific in-silico populations and proarrhythmic risk | Doherty et al. 2025; Sui et al. 2026; Fogli Iseppe et al. 2021; Bai et al. 2025; Herrera et al. 2025 (atrial); Sato et al. 2026; Dominguez-Gomez et al. 2024 |
| 3. Identifiability and calibration of AP-model conductances | Jæger, Wall & Tveito 2019; Sher et al. 2013; Sarkar & Sobie 2010; Shotwell & Gray 2016; Lei et al. 2022; Whittaker et al. 2020 (review) and 2022 (MBAM); Daly et al. 2018; Johnstone et al. 2016; Groenendaal et al. 2015 |
| 4. Sex-separated identifiability elsewhere in cardiovascular modelling — the design precedent | Lakshmikanthan et al. 2026 (central); Rahmani et al. 2026 (cohort GSA, not sex-split) |
| 5. Inverse problems from the ECG: fields versus conductances | Gima & Rudy 2002; Camps et al. 2024 (MedIA); Camps/Holmes CinC 2025; Coleman et al. 2025 + arXiv:2506.22243 (identifiability caveat); Malik et al. 2026; Qian et al. 2025; Nishikimi et al. 2026; Grandits et al. 2024 (eLife emulator) |
| 6. Cross-sex transfer of trained models | Fogli Iseppe et al. 2021; Bai et al. 2025; Hellgren et al. 2023; Shetty et al. 2025 (forward feature translator — state that it is forward) |
| 7. The FDA/CiPA crossover trials as validation data | Johannesen et al. 2014 and 2016; Vicente et al. 2015 (sex), 2016 (late-I_Na biomarkers), 2019; Burattini et al. 2021; de Bie et al. 2017; Attia et al. 2018; Bystricky et al. 2019/2020; Holmes et al. 2025 |
| 8. Numerical methods for ORd in tissue (short, for the A4 note) | myokit docs and Clerx et al. 2016; Elshrif & Cherry 2014; Spiteri & Dean 2010; Marsh, Ziaratgahi & Spiteri 2012; Cooper, Spiteri & Mirams 2015; Niederer et al. 2011 benchmark |
| 9. Transmural gradients and T-wave genesis (short, for A6) | Yang & Clancy 2012; Peirlinck et al. 2021; Opthof et al. 2007; Boukens et al. 2017; Glukhov et al. 2010; Sobota et al. 2026 (apico-basal) |

For project 05, the review is shorter and should make the segment-versus-beat distinction its spine.

| Project 05 subsection | Papers |
|---|---|
| 1. Inter-patient AAMI beat classification and the DS1/DS2 contract | de Chazal et al. 2004; Mondéjar-Guerra et al. 2019; Lin & Yang 2014; Zhang et al. 2014; Garcia et al. 2017; Mathews et al. 2018; Niu et al. 2020; Wang et al. 2021; Li et al. 2022; Kiranyaz et al. 2016 (patient-specific contrast); Silva et al. 2025 (evaluation-rigour survey) |
| 2. RR and rhythm information as classifier input | de Chazal 2004 (pre/post-RR); Lin & Yang 2014 (normalised RR); SD1/SD2 as scalar features (CinC 2015); Huang et al. 2014 (RR-ratio threshold) |
| 3. Poincaré/Lorenz images as deep-learning input | García-Isla et al. JBHI 2021 (representation origin); García-Isla et al. CinC 2021 (closest work); Hayano et al. 2019; Kisohara et al. 2020; Yao et al. 2024; Jeong et al. 2021; Wu et al. 2025; Lown et al. 2020 (SVM contrast); Esperer et al. 2008 (clinical basis) |
| 4. Image-plus-waveform multimodal fusion for beats | Ahmad et al. 2021; GAF-FusionNet 2025; recurrence-image transformer fusion 2026; Applied Sciences 14:9307 (2024) |
| 5. Why fused models underperform their best branch | Wang et al. CVPR 2020 (Gradient Blending); OGM-GE; ModDrop; Mondéjar-Guerra 2019 (decision-level fusion) |
| 6. Dataset limits and external validation | PhysioNet mitdb headers; INCART; PTB-XL; Chapman–Ningbo; CPSC-2018 |

## Six verification tasks and five experiments reviewers will demand

Before any novelty sentence is written, five sources must be read in full because each could overturn a verdict above. **Sui et al. 2026 (Europace, PMC13317967)** is the highest priority: its "regression and channel-sensitivity analysis" on male and female 1D cables with pseudo-ECG is described only at abstract level, and if that regression runs *from* pseudo-ECG features *to* conductances it is substantially closer prior art for A1 and A2 than it currently appears. **Zhu, Nebot, Plappert, Gillette & Oomen, "Inclusive computational models of the heart: sex as a biological variable" (AJP-Heart, epub 18 Sep 2026, doi:10.1152/ajpheart.00502.2026)** returned HTTP 403 in two sessions; its stated purpose is to map gaps in sex-inclusive cardiac modelling, so it is the single source most likely to either confirm the A1/A2 gap or name someone who has filled it, and its volume and page details (331, H2214–H2244) are so far unverified. **García-Isla's PhD thesis** (Politecnico di Milano, 2022, [PDF](https://www.politesi.polimi.it/retrieve/99e58987-f14a-4a4b-ae60-bafbfa6a6b9c/PhD_Thesis_GGI_r_final.pdf)) is the equivalent risk for project 05 — a per-beat or MIT-BIH extension of the Poincaré-image CNN would move B from 3 to 2. **Qian et al. 2025 and Malik et al. 2026** full texts should be checked for any per-sex parameter-recoverability analysis. And a **manual Google Scholar pass from a normal browser is mandatory**, because Scholar was blocked in every session: the minimum queries are *identifiability ion channel conductance male female ventricular model*; *sex-specific inverse ECG conductance inference*; *Poincaré image beat classification MIT-BIH inter-patient*; plus Scholar "cited by" on Jæger 2019, Fogli Iseppe 2021, Nishikimi 2026 and García-Isla CinC 2021. Add a targeted scan of CinC 2024–2026 proceedings indexes by hand, since those years are poorly covered by every API used here.

The experiments reviewers will ask for are foreseeable and cheap relative to the cost of being asked at revision. For project 05, the decisive ablation is **ResNet plus the same 33 raw RR values (as an MLP or small 1D CNN) versus ResNet plus the Poincaré image**: without it, the 2D branch is indefensible as anything but a re-encoding. Pair that with **at least five seeds, a paired test across seeds and a patient-clustered bootstrap over DS2 records**, per-class Se/+P/F1 reported alongside both four-class and N/S/V macro-F1, and an honest statement that the current +0.013 is within noise. For project 36, three checks matter. Test the **J_rel time-constant-floor explanation** for A4 directly, by logging τ_rel and Ca_jsr at failure, by raising the floor to 0.005 ms as MonoAlg3D does, and by confirming which states myokit's `rl=True` actually treats as Hodgkin-Huxley form for ORd. Run the **ten Tusscher/Priest I_Na replacement** that Peirlinck used, to test whether the A4 instability and the 231-versus-221 ms APD discrepancy are both artefacts of unmodified ORd I_Na — Elshrif & Cherry already showed that substituting the TP06 I_Na "nearly doubles the maximum CV" of ORd, whose 37.8 cm/s they called "unphysiologically slow." And complete the **multi-beat transmural coupling test** for A5, reporting whether the female M-cell 2:1 pattern survives electrotonic load, since Yang & Clancy's damping argument predicts it will not.

## How this search was actually done, and where it is thin

Five independent sweeps were run, each logging its own queries. **Europe PMC's REST API was the workhorse and never failed** (`https://www.ebi.ac.uk/europepmc/webservices/rest/search`, with `resultType=core` for abstracts and `fullTextXML` for open-access full text); it indexes PubMed/MEDLINE, PMC, bioRxiv, medRxiv and Research Square, which is why Frontiers, PLoS, J Physiol and Phil Trans A were not searched as separate sites. Roughly 25 query strings were run for identifiability alone, the most productive being `(identifiability OR "Fisher information" OR "collinearity") AND (sex OR female OR male) AND (cardiac OR ventricular) AND ("action potential" OR "ion channel" OR conductance)` and `(collinearity OR "Brun") AND identifiability AND (cardiac OR heart)`. Tight conjunctions returning **zero hits** are themselves evidence worth reporting in a paper's methods: `ABSTRACT:"inverse" AND ABSTRACT:"conductance" AND ABSTRACT:"electrocardiogram" AND ABSTRACT:"neural network"` → 0, and the PubMed E-utilities query `ECG AND ("ion channel block" OR conductance) AND (inverse OR "neural network") AND dofetilide AND sex` → 0. Full-text acronym searches gave small tractable sets (`"ecgrdvq"` → 15 hits, `"ecgdmmld"` → 8).

**Citation chasing was the single most productive technique and is the one to learn.** The Semantic Scholar citations endpoint was paginated exhaustively over both FDA trial papers — `api.semanticscholar.org/graph/v1/paper/DOI:10.1038/clpt.2014.155/citations?fields=title,year,externalIds,venue&limit=100&offset=...` returned 257 citations and `DOI:10.1002/cpt.205/citations` returned 145, merging to **325 unique citing works, 31 citing both** — then screened by keyword. This matters because acronym searching is only a lower bound on dataset reuse: many papers name the trial in prose or cite only Johannesen. Note the API disagreement worth knowing about: Europe PMC's `citedByCount` for the same papers was 200 and 116, well below Semantic Scholar's counts.

**What was blocked, consistently.** Google Scholar returned HTTP 302 to a consent or bot-check URL in every attempt and yielded nothing, so Scholar-only material — theses, many conference abstracts, non-indexed preprints — is entirely uncovered. Semantic Scholar's search endpoint returned HTTP 429 on all queries in three of the five sweeps, working only in the two where citation chasing was used. PubMed HTML pages hit a cookie wall and nature.com redirected to an authentication endpoint, both worked around via PMC copies; medRxiv full text, ScienceDirect, ResearchGate and `journals.physiology.org` PDFs all returned 403. IEEE Xplore document pages rendered empty, so IEEE metadata came from Crossref. CinC PDFs were reachable but had to be converted locally with `pdftotext` because the fetch tool could not read the compressed streams. arXiv's API returned no entries for `all:"sex-specific" AND all:"electrocardiogram" AND all:"inference"`, and arXiv is not in Europe PMC's preprint index — a real hole for ML-venue work. Source code was inspected directly where documentation was silent (myokit's `ohara-2011.mmt`, MonoAlg3D's ORd C file), and GitHub issue search was used unauthenticated until rate-limited at roughly ten calls.

**To replicate this by hand**, work in this order: run the Europe PMC web interface with the query strings above; for each of the four or five closest papers, open Scholar's "cited by" and screen the first 100 titles; read the full text of every paper you plan to call "the closest prior work," because three verdicts in this report changed on full text (Camps CinC 2025, Burattini 2021, Fogli Iseppe 2021) and one note was wrong about a paper's existence purely from a failed web search; check the specialist venues the APIs miss by hand (CinC archives year by year, EMBC, ICASSP, and for project 05 the CNKI Chinese Holter literature on Lorenz-RR 散点图); and record every zero-hit query, because a documented absence is a citable methods sentence while an undocumented one is just a guess.

## Conclusion

The sharpest lesson from these five sweeps is that novelty in computational cardiology now lives in the *conjunctions*, not the components, and the conjunctions are closing fast. Every item scored here, the student's two ideas and project 05 as well as the additions, has a 2021–2026 paper sitting one variable away from it: Lakshmikanthan did sex-split identifiability in a different organ system last year, Nishikimi did ECG-to-conductance inversion without sex, Qian found the sex difference in an inferred potassium conductance without splitting the estimator, Fogli Iseppe built the transfer matrix on cellular rather than ECG inputs, and García-Isla proposed the Poincaré-plus-beat-classifier pairing as future work in 2021 and never did it. That density means the honest framing is not a weaker claim but a stronger paper: a contribution positioned as *"the ion-channel counterpart of Lakshmikanthan's sex-separated identifiability design, answering the identifiability question Nishikimi listed as a limitation"* is both more defensible and more interesting than an unqualified first.

Two practical consequences follow. First, the dependency ordering is now clear: A1 is the most novel claim and also the prerequisite for A2 and A3, because reviewers in ECG inverse work raise conductance identifiability immediately — so publishing or at least writing A1 first converts the field's standard objection into the project's own result. Second, project 05 does not currently have a novelty problem; it has a measurement problem. The representation is genuinely unoccupied, but a +0.013 macro-F1 gain inside a 0.032 seed SD, sitting 0.06–0.10 below 2014-era feature baselines, cannot support any claim at all. Fix the baseline, run the raw-RR ablation, and the novelty argument becomes worth making. Until then, the most valuable sentence the student can write about project 05 is the one that states what the number does not yet show.
