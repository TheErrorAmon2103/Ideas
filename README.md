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
| Sex × layer forward model (single cell) | ✅ O'Hara-Rudy 2011 + Peirlinck 2021 sex × (endo/mid/epi) scaling |
| Transmural strand + pseudo-ECG | ✅ runs; numerical pitfall found and fixed (below) |
| Cell-level identifiability (upper bound) | ✅ first results below |
| Strand pseudo-ECG, sex × LQT1/2/3 | ✅ single beat each; LQT2 also over 4 beats (finding 5) |
| ECG-level identifiability | ⬜ needs a forward model with apex-base geometry (see findings) |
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
run_cell_identifiability.py identifiability from the APs of all three layers (upper bound)
run_strand.py               strand pseudo-ECGs for men and women x control / LQT1 / LQT2 / LQT3
run_identifiability.py      the same analysis on the strand's ST-T waveform (not yet trustworthy, see below)
run_multibeat.py            several consecutive tissue beats, to test whether single-cell beat-to-beat failures survive coupling
analyse_loss.py             splits each Cramer-Rao bound into insensitivity vs confounding (no simulation)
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
| [`reading-queue.md`](docs/reading-queue.md) | What is still unread and why, in priority order. Peirlinck 2021 is a **correctness** check, not a novelty one, and is the only remaining item that can make the work wrong rather than merely incomplete. |
| [`HANDOFF.md`](docs/HANDOFF.md) | Enough context to continue this project with any AI or collaborator. |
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
.venv/bin/python run_strand.py                       # 8 tissue runs, 5-12 min each on 4 CPU cores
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

**1. Female cells repolarise later in every layer** (1 Hz pacing, steady state):

| APD90 (ms) | Endo | Mid | Epi |
|---|---|---|---|
| Male | 233 | 302 | 231 |
| Female | 310 | 370 | 288 |

The direction and size agree with Yang & Clancy 2012 (male endo 264 ms, female 312–335 ms).

![Action potentials](results/action_potentials_control.png)

**2. A numerical trap in tissue simulations of ORd.** myokit's tissue solvers use forward Euler. At
dt ≥ 0.0025 ms (including the solver's default 0.005 ms, and also with Rush-Larsen), cells excited by
their *neighbours* rather than by the stimulus show runaway subspace calcium (> 2 mM). Mid-wall
cells then never repolarise. This looks like an arrhythmia but is purely numerical. It
reproduces in two independent solvers (`SimulationOpenCL`, `Simulation1d`). Pacing every cell
hides it, and at dt = 0.001 ms a propagated mid cell matches the single-cell CVODES APD90 exactly
(319 ms). Anyone simulating sex-specific mid-myocardial cells in tissue should check this before
interpreting "repolarisation failure".

**3. The male strand has almost no transmural repolarisation gradient.** In tissue, coupling pulls
the three layers' APDs together (male endo/mid/epi 266/265/245 ms). Male epi and endo cells also
have almost the same APD in Peirlinck's table (231 vs 233 ms). Together, this leaves a
transmural dispersion of only ~21 ms, with the epicardium repolarising *after* the endocardium.
The male pseudo-ECG T wave is therefore tiny and biphasic. Peirlinck's upright T waves come from
whole-heart geometry (apex-base and chamber differences), which a 1D strand lacks. A
spacing test (0.02 vs 0.01 cm) changed this small T wave substantially (correlation 0.85), so
ECG-level identifiability on a 1D strand would be fragile. That analysis waits for a forward model
with apex-base heterogeneity (e.g. reaction-Eikonal on a ventricular mesh with lead fields).

**4. Cell-level identifiability: the upper bound.** Under full-waveform observation of all three
wall layers at 1 mV noise, all 12 conductances are locally identifiable in both sexes, with
precision spanning a 48-fold range. An ECG is a lossy projection of these APs, so this bounds what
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
| Condition number of the sensitivity matrix | 476 | 228 |
| Best determined | I_Kr (SD of log ≈ 0.006) | I_Kr (0.005) |
| Worst determined | CMDN 0.26, Jrel 0.23, I_Ks 0.11 | CMDN 0.14, IKb 0.08, I_NaL 0.07 |
| I_Ks | 0.11 | 0.06 (better in women) |
| Jrel (Ca release) | 0.23 | 0.07 (better in women) |
| I_to | 0.018 | 0.041 (better in men) |
| Most collinear triple (γ) | I_NaL / I_Ks / Jrel (9.7) | I_Ks / NCX / CMDN (7.4) |

Values are Cramér-Rao bounds on the SD of log(conductance), estimated jointly with all other
conductances, at the baseline of each sex. γ is the Brun 2001 collinearity index; > 10–15 means
practically non-identifiable. Caveats: this is a *local* analysis at one point per sex, for one
model and one table, and real recordings are not noise-free three-layer APs.

**4b. The loss has two different causes, and they need different fixes.** `analyse_loss.py` divides
each bound by the bound that would hold if all other parameters were known exactly:

| | alone (M) | joint (M) | loss | alone (F) | joint (F) | loss |
|---|---|---|---|---|---|---|
| I_NaL | 0.0050 | 0.0837 | 16.8× | 0.0060 | 0.0718 | 11.9× |
| I_Ks | 0.0069 | 0.1105 | 15.9× | 0.0046 | 0.0621 | 13.5× |
| I_NaCa | 0.0034 | 0.0426 | 12.7× | 0.0025 | 0.0316 | 12.4× |
| I_Kb | 0.0051 | 0.0594 | 11.7× | 0.0065 | 0.0801 | 12.4× |
| J_rel | 0.0270 | 0.2265 | **8.4×** | 0.0366 | 0.0662 | **1.8×** |
| CMDN | **0.0824** | 0.2635 | 3.2× | **0.0314** | 0.1370 | 4.4× |

- **Confounding-limited** (I_NaL, I_Ks, I_NaCa, I_Kb, I_CaL): alone these are among the best-seen
  parameters in the model (0.002–0.007) and lose 10–17× to compensation by others. Addressable by
  experimental design — varied pacing, multiple drug conditions, re-parameterisation.
- **Sensitivity-limited** (CMDN above all, then J_rel, I_NaK, I_to): CMDN is 0.082 even with
  everything else known. **No change to stimulus or sampling can fix this**, because CMDN and J_rel
  carry no transmembrane charge — a voltage measurement is blind to them by construction.
- **I_NaCa is the confounding hub**: it appears in 8 of the 15 worst collinear subsets in men and
  12 of 15 in women.

**4c. The female calcium-release advantage is decoupling, not sensitivity — correcting the earlier
reading.** This README previously explained the sex differences as women's longer APs giving slow
currents and calcium handling "more time to shape the plateau, so these are easier to see". For
J_rel that is wrong. The female *alone* bound is slightly **worse** (0.0366 vs 0.0270): in isolation
the female AP sees calcium release marginally *less* well. The entire 3.4× advantage comes from the
loss factor falling from 8.4× to 1.8× — in women J_rel is nearly decoupled from the other
parameters, while in men it is tangled with I_NaL and I_Ks (the worst male triple, γ = 9.7).

*Hypothesis, untested:* the longer female AP separates the two processes in time, so calcium release
finishes before the late repolarising currents act, whereas the shorter male AP makes them
simultaneous and therefore confounded. **Test:** lengthen the male AP artificially (reduce G_Kr, or
pace slower) and see whether male J_rel decoupling approaches the female value. If it does, the sex
difference in identifiability is a consequence of action potential duration rather than of the
conductance table. See [`docs/how-to-improve-identifiability.md`](docs/how-to-improve-identifiability.md).

**5. Tissue coupling suppresses the female LQT2 mid-wall failure.** An isolated female mid cell with
I_Kr halved fails to repolarise on every other beat (2:1, CVODES). In the coupled strand, it does not:
after the first beat, every cell in both sexes repolarises on every beat (4 beats at 1 Hz, dt 0.001 ms).

| Time above −60 mV (ms), beats 2–4 | Endo | Mid | Epi |
|---|---|---|---|
| Male LQT2 | 363 | 359 | 334 |
| Female LQT2 | 435–440 | 445–456 | 408–414 |

The first female beat is a transient. Its mid cells start from the isolated-cell state, part-way through a
failed beat, at −25 mV. This also explains the anomalous 558 ms female LQT2 QT in the single-beat
runs, which recorded only that first beat. Single-beat tissue results should therefore discard the first
beat whenever an isolated cell is not periodic at 1:1. Coupling to the better-repolarising endo and epi
layers is the likely rescue. A 1D strand is a strong coupling case, so this does not rule out
mid-wall failure in a thicker or less coupled 3D wall.

![LQT2 over four tissue beats](results/multibeat/multibeat_LQT2.png)

## Next steps

1. Add apex-base heterogeneity and a cheap ECG forward model, then repeat the identifiability
   analysis on 12-lead-like signals and compare with the cell-level bound per sex.
2. Train a Gaussian process emulator per sex on a few hundred forward simulations (planned from the
   start), so that analyses which need thousands of runs become cheap. Use it for *global*
   identifiability per sex: the posterior width of each conductance across the whole parameter
   range, not only at the baseline point used in finding 4.
3. Sample populations of conductances per sex and train male-only, female-only and pooled
   inverse networks, testing cross-sex transfer.
4. Apply them to ECGRDVQ: the pre-registered prediction is that inferred G_Kr falls with dofetilide
   concentration while other conductances stay flat, with placebo as the negative control.

## References

- O'Hara T, Virág L, Varró A, Rudy Y. Simulation of the undiseased human cardiac ventricular action potential. *PLoS Comput Biol* 2011;7:e1002061.
- Peirlinck M, Sahli Costabal F, Kuhl E. Sex differences in drug-induced arrhythmogenesis. *Front Physiol* 2021;12:708435.
- Yang PC, Clancy CE. In silico prediction of sex-based differences in human susceptibility to cardiac ventricular tachyarrhythmias. *Front Physiol* 2012;3:360.
- Gaborit N et al. Gender-related differences in ion-channel and transporter subunit expression in non-diseased human hearts. *J Mol Cell Cardiol* 2010;49:639–646.
- Gima K, Rudy Y. Ionic current basis of electrocardiographic waveforms: a model study. *Circ Res* 2002;90:889–896.
- Brun R, Reichert P, Künsch HR. Practical identifiability analysis of large environmental simulation models. *Water Resour Res* 2001;37:1015–1030.
- Clerx M et al. Myokit: a simple interface to cardiac cellular electrophysiology. *Prog Biophys Mol Biol* 2016;120:100–114.
