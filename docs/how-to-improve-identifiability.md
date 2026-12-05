# How to increase identifiability, and how to close the gap

5 Dec 2026. These are two different questions and the answers pull in opposite directions.
Increasing identifiability makes the numbers better. Closing the gap makes them worse. Doing the
second is what makes the first mean anything.

## First: your own data already says which fix applies to which parameter

`analyse_loss.py` splits each parameter's Cramer-Rao SD into its two causes.

- **alone** = the SD if every *other* parameter were known exactly. Large means the waveform barely
  moves when this parameter changes: **insensitive**.
- **joint / alone** = the price of not knowing the others. Large means other parameters compensate
  for it: **confounded**.

| param | alone (M) | joint (M) | loss | alone (F) | joint (F) | loss |
|---|---|---|---|---|---|---|
| I_NaL | 0.0050 | 0.0837 | 16.8× | 0.0060 | 0.0718 | 11.9× |
| I_Ks | 0.0069 | 0.1105 | 15.9× | 0.0046 | 0.0621 | 13.5× |
| I_NaCa | 0.0034 | 0.0426 | 12.7× | 0.0025 | 0.0316 | 12.4× |
| I_Kb | 0.0051 | 0.0594 | 11.7× | 0.0065 | 0.0801 | 12.4× |
| I_CaL | 0.0023 | 0.0224 | 9.6× | 0.0033 | 0.0198 | 6.1× |
| **J_rel** | 0.0270 | 0.2265 | **8.4×** | 0.0366 | 0.0662 | **1.8×** |
| I_Kr | 0.0007 | 0.0055 | 7.7× | 0.0007 | 0.0053 | 7.7× |
| J_up | 0.0052 | 0.0292 | 5.6× | 0.0080 | 0.0361 | 4.5× |
| I_K1 | 0.0081 | 0.0276 | 3.4× | 0.0072 | 0.0248 | 3.4× |
| I_NaK | 0.0171 | 0.0549 | 3.2× | 0.0081 | 0.0450 | 5.6× |
| **CMDN** | **0.0824** | 0.2635 | 3.2× | **0.0314** | 0.1370 | 4.4× |
| I_to | 0.0118 | 0.0184 | 1.6× | 0.0179 | 0.0407 | 2.3× |

**Confounding-limited** (high loss, low alone): I_NaL, I_Ks, I_NaCa, I_Kb, I_CaL. Alone these are
among the best-seen parameters in the model (0.002–0.007). The whole problem is compensation. Fixed
by changing the experiment — see §1.

**Sensitivity-limited** (high alone): CMDN is 0.0824 even with everything else known — the worst by
a wide margin. Then J_rel 0.027, I_NaK 0.017, I_to 0.012. The waveform genuinely barely sees these.
**No experimental-design trick helps CMDN.** It needs a different observable. See §3.

**I_NaCa is the confounding hub.** It appears in 8 of the 15 worst collinear subsets in men and
**12 of 15** in women. I_Ks is second (8 and 9). If you fix or re-parameterise one thing, fix I_NaCa.

### A finding that was already in the data: the female J_rel advantage is decoupling, not sensitivity

J_rel is 3.4× better identified in women (0.227 → 0.066). The decomposition says why, and it is not
what you would guess. The female **alone** value is slightly *worse* (0.0366 vs 0.0270) — in
isolation the female AP sees calcium release marginally *less* well. The entire advantage comes
from the loss factor collapsing from **8.4× to 1.8×**. In women J_rel is nearly decoupled from the
other parameters; in men it is tangled with I_NaL and I_Ks (the worst male subset, γ = 9.72).

*Hypothesis, untested:* the longer female action potential separates the two processes in time. The
calcium release transient finishes well before repolarisation begins, so its signature does not
overlap with the late repolarising currents (I_Ks, I_NaL). The shorter male AP makes them
simultaneous, hence confounded. **Testable:** lengthen the male AP artificially (reduce G_Kr, or
pace slower) and see whether male J_rel decoupling approaches the female value. If it does, the sex
difference in identifiability is a consequence of AP duration, not of the conductance table — which
is a sharper and more mechanistic claim than the current one.

## 1. Increasing identifiability — confounded parameters

Ranked by return per unit effort.

1. **Varied pacing.** Jæger 2019 §III show a random stimulation protocol raises the identifiability
   of several currents in all three models they test. Mechanism: different cycle lengths leave the
   cell in different states, so currents with slow or rate-dependent kinetics are exposed instead of
   staying at one operating point. **I_Ks is rate-dependent and is your second-worst parameter**, so
   this targets the problem directly. Cheap: a change to the stimulus protocol. Cite Jæger.
2. **Multiple drug conditions as designed experiments.** Record under control plus a specific block
   (dofetilide for I_Kr, verapamil for I_CaL). Each block changes which currents dominate the
   waveform, so the compensating combinations differ between conditions and the confounding breaks.
   ECGRDVQ already contains exactly these four drugs. Jæger §III C show drug block changes
   identifiability, so cite that rather than asserting it.
3. **Re-parameterise the confounded pairs.** If two parameters only ever appear in a fixed
   combination, estimate the combination and say so, rather than reporting two numbers that are not
   separately recoverable. This is what Lakshmikanthan's FIM stage does — one of each collinear pair
   fixed or moved to the latent space. **Free: it is post-processing of the matrix you already have.**
4. **More beats.** You already have the multibeat runs. Anything with beat-to-beat accumulation
   (calcium loading, I_Ks) is better seen across several beats than one.

## 2. Increasing identifiability — what will *not* work

**Adding more samples of the same waveform.** 900 samples of a smooth voltage trace are highly
redundant; neighbouring samples carry nearly the same information. Going 2 ms → 1 ms doubles the
sample count but adds far less than double the information, and under correlated noise (§4) it may
add almost none. Do it because it matches ECGRDVQ's 1000 Hz, not because it improves the numbers.

## 3. Increasing identifiability — insensitive parameters

CMDN, and to a lesser extent J_rel, cannot be fixed by any change to the stimulus or the sampling.
They barely move the voltage at all, for a physical reason: **they carry no transmembrane charge.**
CMDN buffers calcium and moves nothing; J_rel moves calcium from SR to cytosol, across no membrane
the electrode sees. A voltage measurement is close to blind to both by construction.

The only fix is a different observable, which is prediction 4 in `CLAIM.md`: a mechanical or
calcium measurement sees exactly these. Do not attempt this before the AP→ECG work is done.

## 4. Closing the gap — and why it makes your numbers worse

The gap is between an upper bound computed under a generous assumption and what a real recording
could do. It does **not** close by choosing a better assumption. It closes with data.

1. **Replace independent noise with the real noise covariance.** Estimate Σ from ECGRDVQ pre-dose
   baseline segments (no drug effect, so what remains is noise), then use F = Sᵀ Σ⁻¹ S instead of
   SᵀS/σ². This is the single most defensible upgrade available, it uses data already being pulled
   for the pipeline task, and **it will make every Cramer-Rao bound larger.** That is the point.
2. **Report effective sample size,** not raw N. With noise correlation length τ, effective
   N ≈ N·Δt/τ, which will be well below 260.
3. **Use a measured noise level.** 1 mV on an AP is arbitrary. The ECG-level 5% of T-wave amplitude
   is better. Get the real figure from ECGRDVQ baselines.
4. **Then validate.** Prediction 3 — inferred G_Kr tracking dofetilide concentration with placebo as
   negative control — is what actually closes the gap. A simulation-based bound cannot become a
   statement about real recordings without real recordings.

## What to do before 14 December

**Nothing computational.** Re-running results four days before an abstract deadline risks
discovering something that breaks the abstract. The decomposition in this file required no
simulation — it reads the matrix you already have — and it gives a sharper claim than the current
wording. That is the only thing worth using now.

**January, in order:** varied pacing (§1.1, cheap, Jæger-cited, targets I_Ks) → the J_rel
decoupling test (above, tests whether the sex effect is an AP-duration effect) → correlated noise
(§4.1, makes the claim defensible) → prediction 3 against ECGRDVQ.
