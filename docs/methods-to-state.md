# What the methods section must state, and what it must cite

Written 5 Dec 2026, after reading Jæger, Wall & Tveito 2019 in full.

The reason this file exists: Jæger showed that the identifiability of a conductance depends on the
interval at which the waveform is observed (their Tables I–III). That makes every observation
choice in this project part of the claim rather than an implementation detail. A number reported
without its observation model is not a result.

**State** = a fact about what was done here. **Cite** = the paper that establishes it matters.

## Terminology

Use **sampling interval** or **sampling rate** / **temporal resolution** for how finely the
waveform is read. Do *not* call it wavelength: in cardiac electrophysiology **wavelength** means
conduction velocity × refractory period, the length of tissue occupied by one excitation wave, and
it is the quantity that governs whether reentry can sustain itself. Keep the word free for that.

## Must be stated — cell-level analysis (`run_cell_identifiability.py`)

| Choice | Value |
|---|---|
| Observable | transmembrane potential V_m |
| Sampling interval | **2 ms (500 Hz)** |
| Window | 0–600 ms after the stimulus |
| Layers observed | endo, mid, epi, concatenated |
| Samples | 300 per layer × 3 = **900** |
| Noise model | additive Gaussian, **1 mV SD per sample, assumed independent** |
| Perturbation | **+10% relative**, one-sided finite difference, applied in all three layers |
| Pre-pacing | 300 beats at cycle length 1000 ms |
| Parameters | 12: I_NaL, I_to, I_CaL, I_Kr, I_Ks, I_K1, I_NaCa, I_NaK, I_Kb, J_rel, J_up, CMDN |
| **I_Na excluded** | stated as a choice, with the reason: the 2 ms grid cannot resolve the upstroke, and the ECG feature vector excludes the QRS because conduction is not an inferred parameter. **Jæger find I_Na the most identifiable current in all three models they test, so a reader who knows that paper will ask within thirty seconds.** |

## Must be stated — ECG-level analysis (`run_identifiability.py`)

| Choice | Value |
|---|---|
| Observable | pseudo-ECG, ST-T segment |
| Sampling interval | **2 ms (500 Hz)** |
| Window | **80–598 ms** (QRS excluded, qrs_end 60 ms + 20 ms margin) |
| Samples | **260** |
| Noise model | **5% of T-wave amplitude**, assumed independent |
| Tissue | 1D transmural strand, dt = 0.001 ms, 200 pre-pacing beats |

## Must be cited

| For | Citation |
|---|---|
| That identifiability depends on the observation interval | Jæger, Wall & Tveito 2019, *Chaos* 29:073102, Tables I–III |
| That varied pacing can raise identifiability | Jæger 2019 §III (reproducing their Ref. 15) |
| That drug block changes identifiability | Jæger 2019 §III C |
| Collinearity index and the γ > 10–15 threshold | Brun et al. 2001, *Water Resour Res* 37:1015 |
| Cell model | O'Hara et al. 2011 |
| Sex × layer conductance table | Peirlinck, Sahli Costabal & Kuhl 2021, *Front Physiol* 12:708435 |
| That the inverse problem of electrocardiography is ill-posed | Helmholtz 1853 |

## Two limitations to state plainly, in the paper, before a reviewer finds them

1. **The noise model is the binding assumption, not the sampling.** Two errors point in opposite
   directions and they do not cancel:
   - *Sampling is conservative.* 500 Hz here against 1000 Hz in ECGRDVQ. Real recordings carry
     roughly twice the temporal detail assumed, so on sampling alone this underestimates
     identifiability.
   - *Independence is optimistic.* The Fisher information S^T S / σ² treats each sample's noise as
     independent. Real ECG noise is correlated across neighbouring samples (baseline wander, muscle
     artefact, respiration), so the effective number of independent samples is below 260 and
     independent-noise Fisher information **overstates** the information in the recording.

   So this is an **upper bound dominated by the noise assumption**. Do not describe it as
   conservative without qualification.

2. **"All 12 conductances are locally identifiable" is only true of this observation model.** Jæger
   observe 5 AP biomarkers of one epicardial cell under ±50% perturbations and find most ORd
   currents unidentifiable. This project observes 900 voltage samples across three layers at 1 mV
   noise under a ±10% step. The information content differs by orders of magnitude. Correct
   phrasing:

   > Under full-waveform observation of all three wall layers at 1 mV noise, all 12 conductances
   > are locally identifiable, with precision spanning a 48-fold range.

   `run_cell_identifiability.py`'s docstring already frames this correctly ("upper bound on what any
   ECG could reveal"). The README and the abstract must match it.
