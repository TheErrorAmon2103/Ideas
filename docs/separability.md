# Can the I_Ks / late-I_Na confound be broken?

**Run 13 December 2026.** Scripts: `run_multirate_identifiability.py`,
`run_drug_challenge.py`. Raw output: `outputs/multirate/`, `outputs/multirate_fast/`,
`outputs/drug_challenge/`.

## The problem

At 1 Hz, I_Ks and late I_Na are the most collinear pair in the model: gamma 7.49 in men, 9.33 in
women, against a practical non-identifiability threshold of roughly 10-15. That pair is LQT1
against LQT3 — the two subtypes managed most differently (beta-blockade against late-sodium
blockade), and the pair Zhang et al. (Circulation 2000;102:2849-55) identify worst from the ECG
(sensitivity/specificity 47%/63% for LQT3, with typical patterns present in only 65% of LQT3
carriers against 88% for LQT1 and LQT2).

The mechanism is geometric. Late I_Na is inward across the plateau and lengthens the AP; I_Ks is
outward across the same window and shortens it. The measured angle between their sensitivity
vectors is **169.2 degrees in men and 171.3 in women** — very nearly antiparallel. A rise in one
and a fall in the other move the AP almost identically, which is what a high gamma means.

Both experiments below therefore target the *angle*, not the amount of data.

## Controls, in both experiments

Every result is reported against two controls, because an improvement in precision proves nothing
about separability on its own:

* **Sample-count control.** gamma normalises the sensitivity columns, so stacking the same
  recording with itself cannot change it. Both experiments report this arm, and in every case it
  returned gamma and condition number **identical to baseline to every digit**, while the
  Cramer-Rao SD fell by exactly the square root of the repeat factor. Extra data buys precision and
  buys nothing for separability.
* **Window control** (multi-rate only). A fast rate forces a shorter observation window, so 1 Hz
  data was re-analysed truncated to each window the fast rates impose. gamma held at 7.49 / 9.33 at
  600, 550 and 350 ms windows, so the short window is not doing the work.

The 1 Hz arm of both experiments reproduces **7.49** and **9.33**, matching
`run_cell_identifiability.py` exactly from independent code.

## Experiment 1: pacing rate

I_Ks deactivates slowly and accumulates as the diastolic interval shortens — the reason LQT1 events
cluster around exertion. Late I_Na has no comparable accumulation and weighs relatively more at
long cycle lengths, the reason LQT3 events cluster at rest. Opposite rate dependence should rotate
the two vectors apart.

| CL (ms) | bpm | gamma, male | gamma, female | angle, male | angle, female | male mid DI (ms) |
|---|---|---|---|---|---|---|
| 2000 | 30 | 6.46 | 7.03 | 167.4 | 168.4 | — |
| 1000 | 60 | 7.49 | 9.33 | 169.2 | 171.3 | — |
| 600 | 100 | 9.07 | 8.64 | 171.1 | 170.6 | — |
| 500 | 120 | **10.72** | 8.29 | 172.4 | 170.2 | 247.7 |
| 400 | 150 | **1.26** | **4.93** | **111.8** | 163.5 | 158.3 |
| 350 | 171 | *rejected* | *rejected* | — | — | 115.5 |
| 2000+1000+600+400 stacked | — | 2.25 | 3.84 | 143.4 | 158.8 | — |

![gamma and sensitivity-vector angle against pacing rate](../results/multirate/gamma_vs_rate.png)

*Left: the collinearity index for I_Ks against late I_Na. The shaded band is the 10-15 region
conventionally read as practically non-identifiable. Right: the angle between the two sensitivity
vectors, where 180 degrees is exactly antiparallel - the geometric statement of "a rise in one
looks like a fall in the other". Hollow markers at 350 ms are plotted but rejected: the male mid
cell alternates by 12.1 ms there and one logged beat cannot represent an alternating AP. Regenerate
with `plot_separability.py`.*

**It is a threshold, not a trend.** In men gamma gets steadily *worse* from 30 to 120 bpm, reaching
10.72, and then collapses eight-fold between 120 and 150 bpm. The male mid-cell diastolic interval
falls from 247.7 to 158.3 ms across that step, which brackets the I_Ks deactivation time constant;
once diastole is shorter than that constant, I_Ks no longer fully deactivates between beats. That
is a plausible reason for a threshold rather than a trend, but it is a **hypothesis** — the I_Ks
gating variable has not been inspected to confirm it.

**Stacking is not optimal for separability.** The single fast rate alone (1.26) beats all four
rates stacked (2.25) in men, because stacking readmits three rates at which the vectors are
antiparallel. Stacking wins decisively on *precision*: CR-SD on late I_Na is 0.0184 stacked against
0.1469 at 400 ms alone, an eight-fold difference. Fast rate alone for separability; stacking for
precision.

### 350 ms is rejected, and why that matters

The 350 ms results were computed and then **withdrawn**. At that cycle length the male mid cell
alternates: APD90 228.6 / 240.7 / 228.5 / 240.6 / 228.4 / 240.5 / 228.3 / 240.4, an amplitude of
12.1 ms. The female mid cell alternates by 2.5 ms. The feature vector is **one** logged beat, so
which alternans phase it lands on is arbitrary with respect to the perturbation; a perturbation
that flips the phase fabricates an APD change of the alternans amplitude, which is not a
sensitivity. The resulting gamma values (1.39 male, 1.64 female) and any stacked figure including
that block are artefacts and are not used.

`run_multirate_identifiability.py` now measures per-beat APD90 in all three layers before
simulating a rate and rejects any cycle length alternating by more than `--alternans-tol`
(default 2 ms). The contaminated run is kept at `outputs/multirate_fast/` rather than deleted.

**The accepted optimum sits next to the stability boundary.** The male mid cell at 400 ms already
shows a 1.2 ms even/odd oscillation — alternans onset. Maximum separability is reached immediately
adjacent to the rate at which the analysis breaks.

## Experiment 2: mexiletine challenge

Record the AP at baseline and again under late-I_Na block, and treat the **pair** as one
observation. Under block the AP depends much less on late I_Na while its dependence on I_Ks is
largely unchanged, so the ratio of the two sensitivities differs between the two recordings. This
is already how suspected LQT3 is approached clinically.

| Arm | gamma, male | gamma, female | CR-SD late I_Na, male | CR-SD late I_Na, female |
|---|---|---|---|---|
| baseline (1 Hz) | 7.49 | 9.33 | 0.1051 | 0.0973 |
| baseline x2 (control) | **7.49** | **9.33** | 0.0743 | 0.0688 |
| baseline + 30% block | 6.16 | 6.78 | 0.0269 | 0.0303 |
| baseline + 50% block | 3.64 | 4.28 | 0.0173 | 0.0187 |
| baseline + 70% block | **3.05** | **2.42** | **0.0139** | **0.0183** |

Monotone in both sexes.

**The gamma column understates it.** Precision on late I_Na — the parameter that *is* LQT3 —
improves 7.6-fold in men and 5.3-fold in women, against the 1.41-fold (square root of two) the
sample-count control gives. I_Ks precision improves only by about that same square root, which is
the expected signature: the manoeuvre probes late I_Na specifically and not I_Ks.

**Only the paired observation behaves.** The drug-*alone* arm is non-monotone (male 7.42, 4.42,
5.04; female 10.40 at 30% block, *worse* than baseline). The information is in the difference
between the two recordings, not in the drugged state.

## Which manoeuvre, and the clinical caveat

| | best rate result | mexiletine 50% | mexiletine 70% |
|---|---|---|---|
| Men | **1.26** (400 ms alone) | 3.64 | 3.05 |
| Women | 3.84 (stacked) | 4.28 | **2.42** |

Rate wins mathematically in men; the drug wins in women at high block. But **pacing a long-QT
patient at 150 bpm is not a benign manoeuvre**, and the male optimum sits beside the alternans
threshold, whereas a mexiletine challenge is standard care for suspected LQT3 and needs no
arrhythmic rate. The drug challenge is the deliverable one in either sex.

After either intervention the worst remaining pair is no longer I_Ks / late I_Na: it is I_Ks / I_Kb
(4.49) in men and I_Kr / I_Ks (4.96) in women, and nothing approaches the 10-15 threshold.

## Caveats

* **Mexiletine is modelled as a pure fractional reduction of g_NaL.** The real drug blocks peak
  I_Na use-dependently, has some I_Kr block, and its late-I_Na block is itself use-dependent rather
  than a fixed fraction. A pure block is the idealised best case, so the improvement reported here
  is an **upper bound** on what the challenge can buy — the same kind of statement as the
  Cramer-Rao bounds themselves. 70% block is also a large dose; 30-50% is nearer therapeutic.
* The rate threshold between 120 and 150 bpm is **unexplained**. The diastolic-interval argument
  fits but has not been tested against the gating variable.
* Both experiments are local, at one operating point, with 10% perturbations, and the bounds assume
  unbiased estimation, exactly as in the single-rate analysis.
* The male mid cell at 400 ms shows 1.2 ms alternans onset, below the 2 ms rejection tolerance but
  not zero.
