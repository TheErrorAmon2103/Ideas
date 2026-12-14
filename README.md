# Sex-Specific In-Silico Channel Mapping (work in progress)

**Question.** Ion-channel densities differ between women and men and between layers of the
ventricular wall. Which of those channel conductances can actually be *recovered* from
electrical recordings, and is the answer different for women and men?

**Why simulation.** Every myocyte carries every channel, and a surface ECG sees only a heavily
blurred sum of the whole heart's activity, so electrodes cannot "localise channels" directly. The
workable route is to simulate hearts whose conductances are known, generate their electrical
signals, and ask which conductances can be inverted, and how well. This project is the
"identifiability audit" described in [`docs/prior-art-report.md`](docs/prior-art-report.md): build a sex-specific
forward model, measure what is identifiable in each sex *before* training any inverse network,
then validate on real drug-challenge ECGs (FDA ECGRDVQ dofetilide arm, where the true change is
I_Kr block).

## Status

| Step | State |
|---|---|
| Sex × layer forward model (single cell) | ✅ O'Hara-Rudy 2011 + Peirlinck 2021 sex × (endo/mid/epi) scaling, table verified against the paper 5 Dec |
| Transmural strand + pseudo-ECG | ✅ runs; numerical pitfall found and fixed (below) |
| Cell-level identifiability (upper bound) | ✅ 13 parameters, recomputed 5 Dec under the corrected table |
| Strand pseudo-ECG, sex × LQT1/2/3 | ✅ all 8 cases re-run 5 Dec under the corrected table; multi-beat LQT2 too (findings 3, 3b, 5) |
| Can the LQT1/LQT3 confound be broken? | ✅ yes — mexiletine challenge in both sexes, multi-rate stacking in both, faster pacing in women only ([`separability.md`](docs/separability.md)) |
| Numerical convergence (step size, grid spacing, alternans phase) | ✅ all three audited; one result withdrawn as a phase artefact |
| ECG-level identifiability | ⬜ needs a forward model with apex-base geometry (see findings) |
| Robustness to table choice (Yang & Clancy 2012) | 🟨 done, but it answers less than expected: the two tables are **not independent** — 10/13 sex differences hold, the 3 that flip are the rows where the tables genuinely differ ([`sex-tables.md`](docs/sex-tables.md)) |
| Robustness to model choice (ToR-ORd) | ⬜ now the largest open hole — see [`ROADMAP.md`](docs/ROADMAP.md) |
| Mid cell runs with endocardial I_CaL | ⚠️ unresolved, found 14 Dec. Costs the mid cell ~20 ms of APD90 and two-thirds of its Ca transient ([`sex-tables.md`](docs/sex-tables.md) sec. 5) |
| Population sampling + inverse network | ⬜ |
| Validation on ECGRDVQ (dofetilide vs placebo) | ⬜ |

## What's here

```
chanmap/tables.py           Peirlinck 2021 sex x layer conductance factors, sex-specific diffusivity and
                            heart size, channelopathy perturbations (LQT1/2/3, Brugada)
chanmap/cellmodel.py        downloads ORd (Chaste CellML), pins it to its endocardial equations, makes the
                            13 conductances settable, adds pacing and diffusion hooks for tissue runs
chanmap/single_cell.py      steady-state pacing (CVODES) and APD biomarkers
chanmap/strand.py           1D transmural strand (Gima & Rudy layout) on myokit's OpenCL solver + pseudo-ECG
chanmap/ecg_features.py     activation/repolarisation maps, TDR, QT, T peak/area
chanmap/identifiability.py  sensitivity matrix, SVD, Cramér-Rao bounds, collinearity indices
run_single_cell.py          APs for every sex x layer (optionally with a channelopathy)
run_cell_identifiability.py identifiability from the APs of all three layers (upper bound); --table / --layers
show_one_number.py            computes gamma = 7.49 from scratch, printing every stage (~1 min)
run_strand.py               strand pseudo-ECGs for men and women x control / LQT1 / LQT2 / LQT3
run_identifiability.py      the same analysis on the strand's ST-T waveform (not yet trustworthy, see below)
run_multibeat.py            several consecutive tissue beats, to test whether single-cell beat-to-beat failures survive coupling
run_multirate_identifiability.py
                            the same analysis at several pacing rates, singly and stacked; rejects any
                            rate that fails the even/odd phase test
run_drug_challenge.py       baseline and late-I_Na-blocked recordings as one paired observation
run_grid_convergence.py     three-spacing convergence test of the 1D pseudo-ECG
run_iks_gating.py           I_Ks gate accumulation and sensitivity time course against rate
plot_separability.py        the gamma-against-rate figure (reads committed JSON, no simulation)
analyse_loss.py             splits each Cramer-Rao bound into insensitivity vs confounding (no simulation)
analyse_lqt.py              pairwise identifiability of the LQT1/2/3 subtype currents (no simulation)
reproduce.sh                every simulation in dependency order, with measured timings
tests/                      regression guards; pytest tests/ --runslow catches the dt calcium blow-up
results/                    small committed outputs
docs/                       see the index below
```

### docs/

| File | What it is |
|---|---|
| [`prior-art-report.md`](docs/prior-art-report.md) | The novelty report. Scores every claim, and since 5 Dec 2026 carries a **primary-source verification** section: Nishikimi, Sui, Lakshmikanthan, Jæger and Solís-Lemus each read in full text rather than summarised, with the search terms that returned zero. Read the verification section before writing any novelty sentence. |
| [`CLAIM.md`](docs/CLAIM.md) | Dated priority record: the claim, the evidence, four pre-registered falsifiable predictions, and an explicit split of what is mine from what is cited prior art. |
| [`methods-to-state.md`](docs/methods-to-state.md) | Every observation choice that is part of the result (sampling interval, window, sample count, noise model, perturbation size), which claim needs which citation, and the two limitations to state before a reviewer finds them. |
| [`how-to-improve-identifiability.md`](docs/how-to-improve-identifiability.md) | How to raise identifiability (and what will not work), split by whether a parameter is confounding-limited or sensitivity-limited; and why closing the gap to real recordings makes every bound *larger*. |
| [`sex-differences-landscape.md`](docs/sex-differences-landscape.md) | Sex differences across cardiac, neurological and muscular channelopathies, with confidence markers and the binding constraint on which organs have sex-specific models at all. |
| [`clinical-relevance.md`](docs/clinical-relevance.md) | Five routes from "which conductances are recoverable" to "this matters for a patient", ranked by return per unit effort. The strongest is **LQT subtype discrimination**: I_Ks and I_NaL are far more confounded with each other (γ 7.5 male, 9.3 female) than either is with I_Kr, so LQT2 should be readable while separating LQT1 from LQT3 is structurally hard — and LQT1 and LQT3 are managed differently. |
| [`summary-for-mentor.md`](docs/summary-for-mentor.md) · [PDF](docs/summary-for-mentor.pdf) | Two sides, for showing a potential supervisor or collaborator who knows physiology but not simulation. The question in plain language, the clinical motivation, what was done, the numbers, **what is explicitly not being claimed**, and three specific things to check. |
| [`step-robustness.md`](docs/step-robustness.md) | Whether the sex differences survive a change of finite-difference step size (5%, 10%, 20%). Eight of thirteen hold their direction; five flip and have no resolvable sex difference, **I_Kr among them**. Rules out both the baseline-scaling and the longer-female-AP explanations, and shows magnitudes are not stable. |
| [`separability.md`](docs/separability.md) | Whether the I_Ks / late-I_Na confound (LQT1 vs LQT3) can be broken. A modelled mexiletine challenge is the strongest manoeuvre in both sexes, dropping gamma from 7.49 to **3.05** in men and 9.33 to **2.42** in women at 70% block and improving late-I_Na precision 7.6-fold and 5.3-fold. Multi-rate stacking gives **5.09** and **3.84**; faster pacing alone helps women only. Controlled against sample count, observation window and alternans phase. Records what the phase test withdrew, and refutes the I_Ks-deactivation explanation. |
| [`grid-convergence.md`](docs/grid-convergence.md) | Three-spacing convergence test of the 1D pseudo-ECG (0.02 / 0.01 / 0.005 cm). The reference 0.01 cm is **converged** (ST-T r = 0.9994 / 0.9984 against the finest), so the earlier "fragile T wave" claim was wrong — 0.02 cm was simply too coarse. Corrects male TDR to 18 ms and removes the TDR sex difference. |
| [`sex-tables.md`](docs/sex-tables.md) | Where the sex x layer table actually comes from, after reading Yang & Clancy 2012's supplement. **Peirlinck 2021 and Yang & Clancy 2012 are not independent tables**: six of twelve rows are the same numbers times one constant, and Peirlinck's whole mid column is the endocardial ratio times O'Hara-Rudy's own mid factor, because Gaborit 2010 sampled epicardium and endocardium only. One row (I_pCa) does not fit and uses I_CaL's factor. Also records a consequence not yet fixed: the epi and mid cells here run with **endocardial I_CaL**, costing the mid cell ~20 ms of APD90. |
| [`how-the-numbers-are-made.md`](docs/how-the-numbers-are-made.md) | Provenance. Traces gamma = 7.49 from the command line to the printed value in six steps, with the two functions that do the work (three and four lines), a table giving every number in the abstract and the committed file it comes from, and the closed form gamma = 1/sqrt(1 - |cos theta|) that shows why more data cannot break a confound. Run `show_one_number.py` to watch it computed. |
| [`reading-queue.md`](docs/reading-queue.md) | What is still unread and why, in priority order. Peirlinck 2021 is a **correctness** check, not a novelty one, and is the only remaining item that can make the work wrong rather than merely incomplete. |
| [`HANDOFF.md`](docs/HANDOFF.md) | Enough context to continue this project with any AI or collaborator. |
| [`ROADMAP.md`](docs/ROADMAP.md) | What stands between this repo and a paper: the three holes a reviewer will find, the work that closes each with measured cost, the verification debts, and a staged plan. Read this before starting new analysis. |
| [`Connaissance-2027-abstract.docx`](docs/Connaissance-2027-abstract.docx) · [`submit-research.txt`](docs/submit-research.txt) | The JIPMER Connaissance 2027 submission, Part A and Part B. The plain-text copy is the one to diff; the docx is the one to upload. [`abstract-draft.md`](docs/abstract-draft.md) and [`abstract-scaffold.md`](docs/abstract-scaffold.md) are the earlier drafting material. |
| [`trial-task-ecg-pipeline.md`](docs/trial-task-ecg-pipeline.md) · [`task-simulation-speed.md`](docs/task-simulation-speed.md) | Self-contained task specs for collaborators. No cardiac background needed. |
| [`research-notes/`](docs/research-notes) | Raw notes from the prior-art sweeps. Superseded by the report where they disagree. |

## Install and run

```bash
./setup.sh      # apt: SUNDIALS, OpenCL headers + PoCL (CPU OpenCL); pip: myokit, numpy, scipy, matplotlib
```

```bash
.venv/bin/python run_single_cell.py                  # ~1 min
```

```bash
.venv/bin/python run_cell_identifiability.py         # ~6 min
```

```bash
.venv/bin/python run_cell_identifiability.py --table yang_clancy --tag yangclancy   # ~4 min, endo+epi
```

```bash
.venv/bin/python run_strand.py                       # 8 tissue runs, 5-12 min each on 4 CPU cores
```

```bash
.venv/bin/python run_multirate_identifiability.py    # ~3.5 min per rate per sex
.venv/bin/python run_drug_challenge.py               # ~3.5 min per arm per sex
.venv/bin/python run_grid_convergence.py             # ~20 min per sex
.venv/bin/python run_iks_gating.py                   # ~15 min
.venv/bin/python plot_separability.py                # instant, reads committed JSON
```

Or all of it in dependency order, with timings printed as it goes:

```bash
./reproduce.sh
```

The ORd CellML file is downloaded on first use from the
[Chaste CellML collection](https://github.com/Chaste/cellml) into `data/`.

## Model

- **Cell model:** O'Hara-Rudy 2011 human ventricular myocyte (endocardial equations). Its built-in
  epi/mid switches are disabled and replaced by explicit per-layer factors, so every regional
  and sex difference comes from one table.
- **Sex × layer table:** Peirlinck, Sahli Costabal & Kuhl 2021, Table 1. It gives factors for 12
  currents/fluxes for male and female endo, mid and epi, relative to the endocardial baseline. It
  derives from Gaborit 2010 transcript data (20 human hearts) via Yang & Clancy 2012. Other
  published tables disagree (Yang & Clancy 2012 supplement; Doherty 2025, endocardium only), so
  the choice is an assumption to report. Tissue-level sex differences from the same paper:
  female diffusivity two-thirds of male (connexin-43) and a 0.9× heart size.
- **Strand:** 1.65 cm (male) / 1.49 cm (female) of cells 0.01 cm apart. The first 36% are endo,
  the next 27% mid and the last 36% epi (Gima & Rudy 2002). The strand is stimulated at the
  endocardium, and the pseudo-ECG is taken 2 cm beyond the epicardium.
- **Channelopathies** (on top of the sex table; modelling choices, not measurements): LQT1 I_Ks
  ×0.5, LQT2 I_Kr ×0.5, LQT3 late I_Na ×3, Brugada I_Na ×0.5 with I_to ×1.5.

## Findings so far

> **State as of 5 December 2026.** A conductance-table error was found and fixed on 5 Dec (finding
> 4d): Peirlinck's I_pCa scaling row had been applied to the L-type calcium current. Every number
> changed.
>
> - **Recomputed under the corrected table:** findings **1**, **3**, **3b**, **3c**, **4**, **4b**,
>   **4c**, **5**. The strand and multi-beat re-runs completed on 5 Dec.
> - **Verified post-correction** by the slow regression guard
>   (`test_propagated_mid_cell_matches_single_cell_apd`, 8/8 tests pass, 7m23s): finding **2**.
>   It is a solver-convergence result, so the conductance table should not matter — and now
>   that has been checked rather than assumed.
> - **Re-run 13 Dec 2026:** the grid-spacing test inside finding 3, with a third spacing added.
>   It overturned the "fragile" wording — see finding **3** and
>   [`docs/grid-convergence.md`](docs/grid-convergence.md). Nothing in this repo is now
>   un-re-run post-correction.
>
> Findings 3 and 5 both survived the correction, and the re-run made 3 stronger: see the
> intrinsic-versus-tissue gradient argument there. Four claims have been withdrawn — three listed
> in **4d**, plus an apparent female-specific beat-to-beat instability that turned out to be an
> artefact of the error (see **5**). They are recorded rather than deleted.


**1. Female cells repolarise later in every layer** (1 Hz pacing, steady state):

| APD90 (ms) | Endo | Mid | Epi |
|---|---|---|---|
| Male | 245.9 | 287.1 | 236.6 |
| Female | 302.3 | 342.8 | 280.9 |

Women longer by 56.4, 55.7 and 44.3 ms respectively. Against Yang & Clancy 2012 (male endo 264 ms,
female 312–335 ms): the male figure agrees well (245.9 vs 264), the female is about 10 ms below
their range (302.3 vs 312–335). Stated plainly rather than rounded towards agreement.

*These are the corrected values. Before the I_pCa fix of 5 Dec 2026 (see 4d) this table read
233/302/231 and 310/370/288, overstating the sex gap by 20–25%.*

![Action potentials](results/action_potentials_control.png)

**2. A numerical trap in tissue simulations of ORd.** myokit's tissue solvers use forward Euler. At
dt ≥ 0.0025 ms (including the solver's default 0.005 ms, and also with Rush-Larsen), cells excited by
their *neighbours* rather than by the stimulus show runaway subspace calcium (> 2 mM). Mid-wall
cells then never repolarise. This looks like an arrhythmia but is purely numerical. It
reproduces in two independent solvers (`SimulationOpenCL`, `Simulation1d`). Pacing every cell
hides it, and at dt = 0.001 ms a propagated mid cell matches the single-cell CVODES APD90 exactly
(319 ms under the pre-correction table; the *agreement* between the two solvers is the point here,
and it is a convergence result that does not depend on which conductance table is used). Anyone simulating sex-specific mid-myocardial cells in tissue should check this before
interpreting "repolarisation failure".

**3. The male strand has almost no transmural repolarisation gradient — and coupling, not the
conductance table, is why.** *Re-run on 5 Dec 2026 under the corrected table; the finding survives,
and for a better reason than it was first stated.*

In tissue, electrotonic coupling pulls the three layers' APD90s together:

| APD90 in the strand (ms) | Endo | Mid | Epi | Transmural dispersion |
|---|---|---|---|---|
| Male | 263.2 | 261.7 | 244.7 | **20 ms** |
| Female | 315.2 | 311.8 | 291.7 | **18 ms** |

The correction tested this claim rather than merely changing it. In *isolated* cells the male
epi–endo gap widened more than fourfold under the corrected table (2 ms → 9.3 ms). Yet the
dispersion *in tissue* barely moved: 21 ms before, 20 ms after. The intrinsic gradient changed a
lot and the tissue gradient did not, which is direct evidence that coupling — not the sex × layer
scaling — sets transmural dispersion in a 1D strand. The original claim was asserted; this version
is demonstrated.

The male pseudo-ECG T wave is therefore still tiny and negative (amplitude −0.0019 mV, area
−0.083). Peirlinck's upright T waves come from whole-heart geometry (apex-base and chamber
differences), which a 1D strand lacks.

An internal check passed: conduction velocity came out 37.4 cm/s in men and 30.3 cm/s in women, a
ratio of 1.237, against √(0.00108/0.00072) = 1.225 predicted from the sex-specific diffusivities
alone. The solver is reproducing the diffusion scaling it was given.

**The T wave is converged in space; "fragile" was the wrong word.** The grid-spacing test was
re-run on 13 Dec 2026 with the third spacing the original lacked, because two spacings can only
show that two answers differ — they cannot show whether the answer is settling
([`docs/grid-convergence.md`](docs/grid-convergence.md)):

| Pseudo-ECG, ST-T window | r, male | r, female | relative RMS, male | relative RMS, female |
|---|---|---|---|---|
| 0.02 vs 0.01 cm | 0.9175 | 0.8081 | 0.502 | 1.021 |
| **0.01 vs 0.005 cm** | **0.9994** | **0.9984** | **0.045** | **0.077** |

Halving from 0.02 to 0.01 cm changes the waveform substantially; halving again changes it by 4.5%
(men) and 7.7% (women) in RMS. The reference spacing of 0.01 cm is therefore converged. The
original correlation of 0.85 was not evidence that 0.01 cm is unreliable — it was evidence that
0.02 cm is too coarse, which is a different claim, and a two-point test could not separate them.

Two numbers above change as a result. Male TDR is **18 ms** at converged spacing, not the 20 ms in
the table above, so the male-versus-female TDR difference in that table **does not survive
refinement** (both are 18 ms); at `log_interval = 1.0` ms a 2 ms difference was two samples and was
never resolvable. Female QT reads 352 ms at 0.02 cm against 299 ms at 0.005 cm, so any figure
taken from a coarse run is inflated by roughly 50 ms.

ECG-level identifiability on a 1D strand still waits for a forward model with apex-base
heterogeneity (e.g. reaction-Eikonal on a ventricular mesh with lead fields) — but for a different
and better reason than the one previously given here. The T wave is numerically sound and
*physiologically* inadequate: converged, and still tiny and negative, because a 1D transmural
strand has no apex-base or chamber heterogeneity to build an upright T wave from. The limitation
is in the model, not in the solver.

**3b. At the ECG level, the sex gap in QT is large and widens under I_Kr block.** The strand
pseudo-ECG gives a QT interval, which — unlike a single cell's APD — is something you could
actually measure in a patient:

| QT (ms) | Male | Female | Gap |
|---|---|---|---|
| Control | 285 | 336 | **+51** |
| LQT1 (I_Ks ↓) | 291 | 346 | +55 |
| LQT2 (I_Kr ↓) | 395 | 463 | **+68** |
| LQT3 (late I_Na ↑) | 320 | 375 | +55 |

Two things to note. The control gap of 51 ms is larger than the ~20 ms sex difference typically
quoted for human QTc, so the 1D strand overstates it — expected, since it has no geometry and no
heart-rate correction, and worth stating before anyone else does. More interesting is that the gap
*widens* specifically under I_Kr block (+68 ms), the condition in which women are clinically known
to be at higher risk of torsades. That is the right direction, and it is an ECG-level observable
rather than a cell-level one.

**3c. An unexpected result, flagged as a hypothesis rather than a finding.** Transmural dispersion
roughly *halves* under I_Kr block (male 20 → 10 ms, female 18 → 9 ms) even as QT lengthens by
110 ms, and the simulated T wave changes sign between subtypes (T area: control −0.083, LQT1
−0.065, LQT2 +0.026, LQT3 +0.063 in men). If that sign change held in a real torso it would be an
ECG-visible discriminator between LQT subtypes, which is exactly what finding 4's identifiability
analysis says is hard to get from an AP alone — see `docs/clinical-relevance.md`.

**It should not be believed yet.** These T-wave amplitudes are 0.0003–0.0019 mV, the spacing test
above shows the 1D T wave is unstable at this size, and a 1D strand has none of the geometry that
produces a real T wave. This is recorded as something to test once a geometric forward model
exists, not as a result.

**4. Cell-level identifiability: the upper bound.**
> **Narrowed 13 Dec 2026.** A reviewer asked whether the sex differences could be an artefact of
> parameter scaling. Repeating the analysis at three perturbation sizes shows the *direction*
> survives for calcium handling and I_Ks (women better) and I_Kb (men better) — I_NaK only
> marginally, I_NaL not at all — but
> **not** for I_to, I_CaL, I_pCa, I_Kr or I_K1 — and *magnitudes* are not stable at all. Report
> directions, not fold-changes. Full table: [`docs/step-robustness.md`](docs/step-robustness.md).
 Under full-waveform observation of all three
wall layers at 1 mV noise, all 13 conductances are locally identifiable in both sexes, but with
wildly uneven precision: the best-determined and worst-determined parameter differ 106-fold in
men (I_Kr 0.0051 vs calmodulin 0.5424) and 61-fold in women (I_Kr 0.0059 vs I_pCa 0.3603). An ECG is a lossy projection of these APs, so this bounds what
any ECG-based method could achieve with this model.

**This is a statement about one observation model and is meaningless without it.** The features are
V_m sampled every 2 ms (500 Hz) from 0–600 ms after the stimulus, 300 points per layer × 3 layers =
900 samples, perturbed +10%, with additive Gaussian noise of 1 mV SD per sample *assumed
independent*. Identifiability depends on the observation interval (Jæger et al. 2019), so the
interval is part of the result. For contrast, Jæger observe five AP biomarkers of a single
epicardial cell under ±50% perturbations and find most ORd currents **unidentifiable** — the
orderings agree with ours (I_Kr best; I_Ks, I_NaL, I_Kb, I_NaK in the bottom half of both) but the
verdicts differ because the information content differs by orders of magnitude. See
[`docs/methods-to-state.md`](docs/methods-to-state.md). I_Na is excluded deliberately: the 2 ms grid
cannot resolve the upstroke, and the ECG features exclude the QRS because conduction is not an
inferred parameter.

![Cell-level identifiability](results/cell_identifiability.png)

| | Men | Women |
|---|---|---|
| Condition number of the sensitivity matrix | 1009 | 612 (better conditioned) |
| Best determined | I_Kr (SD of log 0.0051) | I_Kr (0.0059) |
| Worst determined | CMDN 0.54, Jrel 0.38, I_pCa 0.27 | I_pCa 0.36, Jrel 0.14, CMDN 0.15 |
| I_Ks | 0.158 | 0.108 (better in women) |
| Jrel (Ca release) | 0.383 | 0.137 (better in women, 2.8×) |
| CMDN | 0.542 | 0.151 (better in women, 3.6×) |
| I_to | 0.0376 | 0.0282 (**better in women** — this reversed, see 4d) |
| Most collinear triple (γ) | I_NaL / I_Ks / J_up (12.3) | I_NaL / I_Ks / Jrel (13.1) |

Values are Cramér-Rao bounds on the SD of log(conductance), estimated jointly with all other
conductances, at the baseline of each sex. γ is the Brun 2001 collinearity index; > 10–15 means
practically non-identifiable. Caveats: this is a *local* analysis at one point per sex, for one
model and one table, and real recordings are not noise-free three-layer APs.

**4b. The loss has two different causes, and they need different fixes.** `analyse_loss.py` divides
each bound by the bound that would hold if all other parameters were known exactly:

| | alone (M) | joint (M) | loss | alone (F) | joint (F) | loss |
|---|---|---|---|---|---|---|
| I_Ks | 0.0069 | 0.1578 | 22.9× | 0.0051 | 0.1081 | 21.4× |
| I_NaL | 0.0050 | 0.1051 | 21.2× | 0.0051 | 0.0973 | 19.1× |
| I_NaCa | 0.0038 | 0.0715 | 18.8× | 0.0026 | 0.0362 | 13.8× |
| J_rel | 0.0250 | 0.3830 | **15.3×** | 0.0349 | 0.1367 | **3.9×** |
| I_Kb | 0.0048 | 0.0706 | 14.6× | 0.0058 | 0.0788 | 13.5× |
| J_up | 0.0084 | 0.0917 | 10.9× | 0.0122 | 0.0459 | 3.8× |
| CMDN | 0.0517 | 0.5424 | 10.5× | 0.0306 | 0.1509 | 4.9× |
| I_Kr | 0.0007 | 0.0051 | 7.3× | 0.0007 | 0.0059 | 8.8× |
| I_pCa | **0.1176** | 0.2738 | 2.3× | **0.1416** | 0.3603 | 2.5× |
| I_to | 0.0215 | 0.0376 | 1.7× | 0.0163 | 0.0282 | 1.7× |

- **Confounding-limited** (I_Ks, I_NaL, I_NaCa, J_rel in men, I_Kb): alone these are among the
  best-seen parameters in the model (0.004–0.007) and lose 14–23× to compensation by others.
  Addressable by experimental design — varied pacing, multiple drug conditions, re-parameterisation.
- **Sensitivity-limited** (**I_pCa above all**, then CMDN and J_rel): I_pCa is 0.118 (men) and
  0.142 (women) even with every other parameter known exactly, and loses only 2.3–2.5× to
  confounding. **No change to stimulus or sampling can fix this.** For CMDN and J_rel the reason is
  that they carry no transmembrane charge, so a voltage measurement is blind to them by
  construction; for I_pCa it is that the sarcolemmal pump is a small background current.
- **I_NaL and I_Ks are the confounding hubs.** I_Ks appears in **all 15** of the worst collinear
  subsets in women and 12 of 15 in men; I_NaL in 12 of 15 in both. *This replaces the earlier claim
  that I_NaCa was the hub, which was an artefact of the I_pCa/I_CaL error (see 4d).*
- **The worst triples now exceed Brun's threshold.** γ = 12.3 for {I_NaL, I_Ks, J_up} in men and
  13.1 for {I_NaL, I_Ks, J_rel} in women, inside the γ > 10–15 band Brun 2001 calls practically
  non-identifiable. Under the old (erroneous) 12-parameter run the worst was 9.7, just below. So
  "all parameters are locally identifiable" is formally true — the condition number is finite — but
  **specific triples are practically non-identifiable and this must be stated.**

**4c. The female calcium-release advantage is decoupling, not sensitivity — correcting the earlier
reading.** This README previously explained the sex differences as women's longer APs giving slow
currents and calcium handling "more time to shape the plateau, so these are easier to see". For
J_rel that is wrong. The female *alone* bound is **worse** (0.0349 vs 0.0250): in isolation the
female AP sees calcium release *less* well. The entire 2.8× joint advantage comes from the loss
factor falling from **15.3× to 3.9×** — in women J_rel is far less confounded, while in men it is
tangled with I_NaL and I_Ks. *This finding survived the I_pCa correction unchanged in direction and
with a larger absolute effect, which is the strongest evidence available that it is real rather
than an artefact of one table.*

*Hypothesis, untested:* the longer female AP separates the two processes in time, so calcium release
finishes before the late repolarising currents act, whereas the shorter male AP makes them
simultaneous and therefore confounded. **Test:** lengthen the male AP artificially (reduce G_Kr, or
pace slower) and see whether male J_rel decoupling approaches the female value. If it does, the sex
difference in identifiability is a consequence of action potential duration rather than of the
conductance table. See [`docs/how-to-improve-identifiability.md`](docs/how-to-improve-identifiability.md).

**4d. Retractions forced by the I_pCa correction (5 Dec 2026).** `chanmap/tables.py` had applied
Peirlinck's I_pCa scaling row to the L-type calcium current. The fix changed every number above.
Three previously stated claims do not survive and are withdrawn rather than quietly dropped:

1. **"I_to is better identified in men."** It was 0.018 (men) vs 0.041 (women). It is now
   **0.0376 (men) vs 0.0282 (women) — better in women.** The direction reversed. This falsifies half
   of sub-claim 3 in [`docs/CLAIM.md`](docs/CLAIM.md) ("men's more prominent epicardial notch
   exposes I_to"), which has been corrected there.
2. **"I_NaCa is the confounding hub."** It is now I_Ks and I_NaL (see 4b).
3. **"I_Kr is marginally better identified in women."** 0.0055 vs 0.0053 before, 0.0051 vs 0.0059
   now — the sign flipped and both gaps are far too small for a local analysis at one operating
   point to resolve. The defensible statement is that **I_Kr is the best-identified conductance in
   both sexes, by a wide margin, with no resolvable sex difference.**

**New finding from the same correction: the sex difference Peirlinck encode in I_pCa is nearly
invisible to an action potential.** I_pCa is the second-worst-identified parameter in the whole set
(0.274 men, 0.360 women) and is almost purely sensitivity-limited — 0.118/0.142 even with every
other parameter known exactly. Yet it carries the largest sex × layer factor in their table (up to
3.17×). So most of the *observable* sex difference in the action potential must come from the other
currents, not from the one that carries the biggest factor. That is worth reporting in its own right.

**5. Tissue coupling suppresses the female LQT2 mid-wall failure — and the correction removed an
apparent instability.** *Re-run on 5 Dec 2026 under the corrected table; the headline survives, one
sub-result disappeared.*

An isolated female mid cell with I_Kr halved fails to repolarise on every other beat (2:1, CVODES).
In the coupled strand it does not: every cell in both sexes repolarises on every beat, across all
four beats at 1 Hz, dt 0.001 ms.

| Time above −60 mV (ms) | Endo | Mid | Epi | Beat-to-beat range |
|---|---|---|---|---|
| Male LQT2 | 361.7–362.1 | 356.8–357.8 | 335.6 | ≤ 1.0 ms |
| Female LQT2 | 427.1–427.6 | 420.4–420.6 | 398.2–398.6 | ≤ 0.5 ms |

**A sub-result that did not survive, recorded because it mattered.** Under the pre-correction table
the female mid layer wobbled markedly from beat to beat — 467.2, 444.6, 452.3, 455.5 ms, a range of
22.6 ms — which looked like a damped alternans, i.e. a borderline instability specific to women.
Under the corrected table that is gone: the same layer reads 420.6, 420.6, 420.5, 420.4 ms, a range
of 0.2 ms, at steady state from the first beat. **The apparent female-specific beat-to-beat
instability was an artefact of the conductance-table error, not a result.** Nothing should be built
on it.

This cuts both ways and both are worth saying. It strengthens the headline — coupling suppresses
the mid-wall failure cleanly, with no residual wobble to explain away — and it removes something
that could have been written up as a near-arrhythmic signal in women. Had the error gone unnoticed,
that is the claim most likely to have been published and then contradicted.

**A second change: the mid layer is no longer the longest in tissue.** Under the corrected table,
coupled mid cells repolarise *before* endo cells in both sexes (female 420.5 vs 427.3 ms; male
357.2 vs 361.9 ms), where previously female mid was the longest layer (467 vs 442 ms). In
*isolated* cells mid is still much the longest (female 342.8 vs 302.3 ms). So the classic
long-APD M-cell signature is present in the cell and abolished by coupling in a 1D strand. That is
consistent with the long-standing observation that M-cell APD prolongation is strongly attenuated
by electrotonic load in intact tissue, but it means this model does not reproduce a mid-wall island
of late repolarisation, and any claim resting on one would not hold here.

Coupling to the better-repolarising endo and epi layers is the likely rescue mechanism. A 1D strand
is a strong-coupling case, so none of this rules out mid-wall failure in a thicker or less
well-coupled 3D wall — which remains the main caveat on this finding.

*An earlier version of this finding discussed a first-beat transient and an anomalous 558 ms female
LQT2 QT. Both were features of the pre-correction runs and are absent now: the corrected strand is
periodic from beat 0. The methodological lesson still stands — discard the first tissue beat
whenever the isolated cell is not periodic at 1:1.*

![LQT2 over four tissue beats](results/multibeat/multibeat_LQT2.png)

## Next steps

Full plan, with measured costs and a venue: [`docs/ROADMAP.md`](docs/ROADMAP.md). In short —

**The one thing to do first.** Read Peirlinck 2021 in full against `chanmap/tables.py`. Everything
here is downstream of that table, one error in it has already been found and corrected (the
I_pCa / I_CaL mix-up on 5 Dec, which changed four findings), and it is a day's reading rather than
a week's compute. It is the only outstanding item that can make the existing work *wrong* rather
than merely incomplete.

Then, in order:

1. **Repeat the cell-level analysis with the Yang & Clancy 2012 sex table.** One day, six minutes
   of compute. Nothing else buys as much credibility per hour: it separates "identifiability is
   sex-dependent" from "Peirlinck's table makes it look that way". If the robust set survives, the
   claim is much stronger; if it does not, that is the finding.
2. **Profile likelihood for I_Ks and late I_Na**, to show whether the confound is a local
   linearisation or a genuine valley.
3. **Repeat with ToR-ORd**, which is what a reviewer will actually ask for.
4. Add apex-base heterogeneity and a cheap ECG forward model, then repeat the analysis on
   12-lead-like signals and compare with the cell-level bound per sex.
5. Train a Gaussian process emulator per sex on a few hundred forward simulations, so that
   analyses needing thousands of runs become cheap. Use it for *global* identifiability: the
   posterior width of each conductance across the whole parameter range, not only at the baseline
   point used in finding 4.
6. Sample populations of conductances per sex and train male-only, female-only and pooled inverse
   networks, testing cross-sex transfer.
7. Apply them to ECGRDVQ: the pre-registered prediction is that inferred G_Kr falls with dofetilide
   concentration while other conductances stay flat, with placebo as the negative control.

**Known open question.** Why faster pacing improves separability in women and not in men is
unexplained — the I_Ks-deactivation hypothesis was tested and refuted
([`separability.md`](docs/separability.md)).

## References

- O'Hara T, Virág L, Varró A, Rudy Y. Simulation of the undiseased human cardiac ventricular action potential. *PLoS Comput Biol* 2011;7:e1002061.
- Peirlinck M, Sahli Costabal F, Kuhl E. Sex differences in drug-induced arrhythmogenesis. *Front Physiol* 2021;12:708435.
- Yang PC, Clancy CE. In silico prediction of sex-based differences in human susceptibility to cardiac ventricular tachyarrhythmias. *Front Physiol* 2012;3:360.
- Gaborit N et al. Gender-related differences in ion-channel and transporter subunit expression in non-diseased human hearts. *J Mol Cell Cardiol* 2010;49:639–646.
- Gima K, Rudy Y. Ionic current basis of electrocardiographic waveforms: a model study. *Circ Res* 2002;90:889–896.
- Zhang L, Timothy KW, Vincent GM, et al. Spectrum of ST-T-wave patterns and repolarization parameters in congenital long-QT syndrome: ECG findings identify genotypes. *Circulation* 2000;102:2849–2855. *(Figures used here are from the NLM record for PMID 11104743; the full text is paywalled and has not been read — see [`ROADMAP.md`](docs/ROADMAP.md).)*
- Brun R, Reichert P, Künsch HR. Practical identifiability analysis of large environmental simulation models. *Water Resour Res* 2001;37:1015–1030.
- Clerx M et al. Myokit: a simple interface to cardiac cellular electrophysiology. *Prog Biophys Mol Biol* 2016;120:100–114.
