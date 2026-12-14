# Can the I_Ks / late-I_Na confound be broken?

**Run 13-14 December 2026.** Scripts: `run_multirate_identifiability.py`,
`run_drug_challenge.py`, `run_iks_gating.py`, `plot_separability.py`. Raw output:
`results/multirate/`, `results/drug_challenge/`.

> **Revised 14 Dec 2026.** An earlier version of this document reported gamma 1.26 for men at
> 150 bpm, called the rate effect a threshold, and explained it by I_Ks failing to deactivate.
> All three are withdrawn. The male 150 bpm point was an alternans-phase artefact, there is no
> threshold, and the gating hypothesis is refuted. The sections below are the corrected account;
> what was withdrawn, and how, is kept at the end rather than deleted.

## The problem

At 1 Hz, I_Ks and late I_Na are the most collinear pair in the model: gamma 7.49 in men, 9.33 in
women, against a practical non-identifiability threshold of roughly 10-15. That pair is LQT1
against LQT3 - the two subtypes managed most differently (beta-blockade against late-sodium
blockade), and the genotype Zhang et al. (Circulation 2000;102:2849-55) identify worst from the
ECG (sensitivity/specificity 47%/63% for LQT3, typical patterns present in only 65% of LQT3
carriers against 88% for LQT1 and LQT2).

The mechanism is geometric. Late I_Na is inward across the plateau and lengthens the AP; I_Ks is
outward across the same window and shortens it. The measured angle between their sensitivity
vectors is **169.2 degrees in men and 171.3 in women** - very nearly antiparallel. A rise in one
and a fall in the other move the AP almost identically, which is what a high gamma means.

Both experiments below therefore target the *angle*, not the amount of data.

## Controls

Every result is reported against controls, because an improvement in precision proves nothing
about separability on its own:

* **Sample-count control.** gamma normalises the sensitivity columns, so stacking the same
  recording with itself cannot change it. In every case this arm returned gamma and condition
  number **identical to baseline to every digit**, while the Cramer-Rao SD fell by exactly the
  square root of the repeat factor.
* **Window control** (multi-rate only). A fast rate forces a shorter observation window, so 1 Hz
  data was re-analysed truncated to each window the fast rates impose. gamma held at 7.49 / 9.33
  at 600, 550 and 350 ms windows.
* **Phase test** (see below). Added 14 Dec after it turned out to be the control that mattered.

The 1 Hz arm of both experiments reproduces **7.49** and **9.33**, matching
`run_cell_identifiability.py` exactly from independent code.

## The phase test, and why amplitude is the wrong guard

The feature vector is **one** logged beat. Under alternans a perturbation can flip the alternans
phase, and the resulting voltage difference is that phase shift rather than a response to the
conductance. The decisive question is therefore not how large the alternans is, but whether the
sensitivity computed from even beats matches the one computed from odd beats.

Male mid cell, cycle length 400 ms:

| | \|S\| I_Ks | \|S\| late I_Na | angle |
|---|---|---|---|
| even beats | 155.84 | 33.92 | 41.4 |
| odd beats | 31.13 | 147.87 | 112.5 |

The magnitudes swap almost entirely, and the even/odd correlation is **r = 0.3814** for I_Ks and
**r = -0.7249** for late I_Na - anticorrelated. That cell's APD alternates by only **1.2 ms**, well
inside the 2 ms amplitude tolerance the first guard used. A 1.2 ms oscillation is quite capable of
being flipped by a 10% perturbation; amplitude does not predict it.

Swept over every sex, layer and cycle length from 1000 to 400 ms, exactly one combination fails:

| | result |
|---|---|
| male mid, 400 ms | I_Ks r = 0.3814, late I_Na r = -0.7249 — **fails** |
| the other 23 combinations | r >= 0.9996 — pass |

`run_multirate_identifiability.py` now runs this test before simulating a rate and rejects any
cycle length whose even- and odd-beat sensitivity columns correlate below `--min-phase-r`
(default 0.99). It replaces the amplitude tolerance entirely.

## Experiment 1: pacing rate

![gamma and sensitivity-vector angle against pacing rate](../results/multirate/gamma_vs_rate.png)

| CL (ms) | bpm | gamma, male | gamma, female | angle, male | angle, female |
|---|---|---|---|---|---|
| 2000 | 30 | 6.46 | 7.03 | 167.4 | 168.4 |
| 1000 | 60 | 7.49 | 9.33 | 169.2 | 171.3 |
| 600 | 100 | 9.07 | 8.64 | 171.1 | 170.6 |
| 500 | 120 | 10.72 | 8.29 | 172.4 | 170.2 |
| 400 | 150 | *fails phase test* | **4.93** | — | 163.5 |
| 350 | 171 | *fails phase test* | *fails phase test* | — | — |
| **stacked** | — | **5.09** (2000/1000/600) | **3.84** (2000/1000/600/400) | 164.0 | 158.8 |

**Faster pacing helps women and does nothing for men.** Every male rate that passes the phase test
makes gamma *worse* as rate rises, from 6.46 at 30 bpm to 10.72 at 120 bpm. The one male rate that
looked dramatic was the artefact. Women improve at 150 bpm, 9.33 to 4.93, and their 400 ms data
passes the phase test at r = 0.9999.

**Rate diversity helps both sexes, and it is the best rate result for men.** Stacking the accepted
rates into one feature vector gives gamma 5.09 in men (against the repeat control pinned at 7.49,
condition number 1009.2 to 614.1) and 3.84 in women. For men the distinction matters: they gain
32% from observing at *several* rates while gaining nothing from pacing *faster*.

Precision improves well beyond the data-volume effect. Male CR-SD on late I_Na is 0.0414 stacked
against 0.0607 for the three-fold repeat control, and on I_Ks 0.0367 against 0.0911.

After stacking, the worst remaining pair is late I_Na / I_Kb (5.23) in men and I_Kr / I_Ks (4.96)
in women; late I_Na / I_Ks falls to 5.09 and 3.84 respectively, and nothing approaches 10-15.

## Experiment 2: mexiletine challenge

Record the AP at baseline and again under late-I_Na block, and treat the **pair** as one
observation. Under block the AP depends much less on late I_Na while its dependence on I_Ks is
largely unchanged, so the ratio of the two sensitivities differs between the two recordings. This
is already how suspected LQT3 is approached clinically. Both arms run at 1000 ms, where every
layer passes the phase test, so none of this is affected by the artefact above.

| Arm | gamma, male | gamma, female | CR-SD late I_Na, male | CR-SD late I_Na, female |
|---|---|---|---|---|
| baseline (1 Hz) | 7.49 | 9.33 | 0.1051 | 0.0973 |
| baseline x2 (control) | **7.49** | **9.33** | 0.0743 | 0.0688 |
| baseline + 30% block | 6.16 | 6.78 | 0.0269 | 0.0303 |
| baseline + 50% block | 3.64 | 4.28 | 0.0173 | 0.0187 |
| baseline + 70% block | **3.05** | **2.42** | **0.0139** | **0.0183** |

Monotone in both sexes.

**The gamma column understates it.** Precision on late I_Na - the parameter that *is* LQT3 -
improves 7.6-fold in men and 5.3-fold in women, against the 1.41-fold (square root of two) the
sample-count control gives. I_Ks precision improves only by about that same square root, which is
the expected signature: the manoeuvre probes late I_Na specifically and not I_Ks.

**Only the paired observation behaves.** The drug-*alone* arm is non-monotone (male 7.42, 4.42,
5.04; female 10.40 at 30% block, *worse* than baseline). The information is in the difference
between the two recordings, not in the drugged state.

## Which manoeuvre

| | men | women |
|---|---|---|
| Multi-rate stacking | 7.49 -> **5.09** | 9.33 -> **3.84** |
| Faster pacing alone | no benefit | 9.33 -> **4.93** |
| Mexiletine, 70% block | 7.49 -> **3.05** | 9.33 -> **2.42** |

The drug challenge is the strongest in both sexes and the only one that is clinically ordinary: it
is standard practice for suspected LQT3 and needs no arrhythmic rate. Multi-rate observation is
second and is the only rate manoeuvre that helps men.

## Refuted: the I_Ks deactivation hypothesis

An earlier version of this document proposed that I_Ks deactivates slowly, so that once the
diastolic interval falls below its deactivation time constant the xs1 gate no longer returns to
rest between beats, I_Ks accumulates, and the two sensitivity vectors rotate apart. That was
tested with `run_iks_gating.py` and **does not hold**.

End-diastolic xs1 in the mid cell, against rate:

| bpm | 30 | 60 | 100 | 120 | 150 |
|---|---|---|---|---|---|
| male | 0.137 | 0.286 | 0.419 | 0.473 | 0.542 |
| female | 0.166 | 0.331 | 0.475 | 0.531 | 0.601 |

I_Ks accumulation is **real** - end-diastolic activation roughly quadruples from 30 to 150 bpm in
both sexes - but it rises as a smooth monotone ramp with no threshold anywhere. A smooth input
cannot produce a switch. And the switch it was invoked to explain was the male 400 ms artefact,
which no longer exists. Nothing now requires this explanation.

The gating run also measured the angle in the mid cell alone, and found the female mid cell does
not rotate at 400 ms (172.3 degrees, against 163.5 for the three layers together). The modest
female rotation that is real therefore comes from the endocardial and epicardial cells, not the
mid cell.

## Withdrawn

| Claim | Why |
|---|---|
| gamma 1.26, men at 150 bpm | male mid fails the phase test (r = 0.38 / -0.72) |
| gamma 2.25, men stacked over four rates | contained the 400 ms block; replaced by 5.09 over three |
| gamma 1.39 / 1.64 at 350 ms | 12.1 ms alternans in the male mid cell, 2.5 ms in the female |
| "a threshold, not a trend" | the threshold was the artefact |
| "men respond to rate, women to the drug" | inverted: faster pacing helps women only |
| "stacking is not optimal for separability" | rested on 1.26 beating 2.25; stacking is now best for men |
| I_Ks deactivation explains the rotation | refuted above |

The contaminated runs are kept at `results/multirate/multirate_4rate.json` (male 400 ms block) and
`multirate_1000_500_350_REJECTED_350.json` rather than deleted.

## Caveats that stand

* **Mexiletine is modelled as a pure fractional reduction of g_NaL.** The real drug blocks peak
  I_Na use-dependently, has some I_Kr block, and its late-I_Na block is itself use-dependent
  rather than a fixed fraction. A pure block is the idealised best case, so the improvement
  reported here is an **upper bound** - the same kind of statement as the Cramer-Rao bounds
  themselves. 70% block is also a large dose; 30-50% is nearer therapeutic.
* **Why faster pacing helps women and not men is unexplained.** The gating hypothesis is refuted
  and nothing has replaced it.
* Both experiments are local, at one operating point, with 10% perturbations, and the bounds
  assume unbiased estimation, exactly as in the single-rate analysis.
* 150 bpm in a long-QT patient is not a benign manoeuvre, whatever the mathematics says.
