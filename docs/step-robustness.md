# Step-size robustness of the sex differences

Run 13 December 2026, prompted by a reviewer asking whether the sex differences in
identifiability could be an artefact of how the parameters were scaled.

The sensitivity matrix is built by finite differences. If the model is nonlinear, the
perturbation size changes the sensitivities, so a sex difference seen at one step size may not
survive another. The analysis was repeated at 5%, 10% and 20%.

Ratio shown is male CR-SD / female CR-SD; above 1 means the parameter is better identified in
women. The question is whether the *direction* holds, not whether the magnitude is stable - it
is not.

| Parameter | 5% | 10% | 20% | Verdict |
|---|---|---|---|---|
| INaL | 2.07 | 1.08 | 1.00 | same side, but within 10% of parity |
| Ito | 0.96 | 1.33 | 1.06 | flips sign |
| ICaL | 0.65 | 1.01 | 0.79 | flips sign |
| IpCa | 1.88 | 0.76 | 1.73 | flips sign |
| IKr | 1.08 | 0.86 | 0.88 | flips sign |
| IKs | 1.39 | 1.46 | 1.24 | **robust** |
| IK1 | 1.09 | 0.99 | 0.95 | flips sign |
| INaCa | 1.80 | 1.97 | 1.90 | **robust** |
| INaK | 1.17 | 1.41 | 1.10 | **robust** |
| IKb | 0.59 | 0.90 | 0.61 | **robust** |
| Jrel | 1.71 | 2.80 | 2.17 | **robust** |
| Jup | 1.19 | 2.00 | 1.65 | **robust** |
| CMDN | 1.91 | 3.60 | 2.16 | **robust** |

Condition-number ratio (male/female): 1.79, 1.65, 1.65 - stable; the problem is
better conditioned in women at every step size.

## What survives

**Robust at all three step sizes** (same side *and* at least 10% away from parity):
`IKs`, `INaCa`, `INaK`, `IKb`, `Jrel`, `Jup`, `CMDN`.

*Corrected 13 Dec 2026.* An earlier version of this table counted a parameter as consistent if the
ratio merely stayed on the same side of 1.0. That let `INaL` through on a margin of 0.13%
(2.0709, 1.0792, **1.0013**) — not a difference. The rule now also requires every step to be at
least 10% away from parity. `INaL` and `INaK` fail it and are no longer claimed.

Calcium handling (calmodulin buffering, SR release, SERCA uptake, Na/Ca exchange) and the slow
potassium currents are better identified in women; `IKb` is better identified in men.

**Flips direction with step size:** `Ito`, `ICaL`, `IpCa`, `IKr`, `IK1`. These all sit near a
ratio of 1.0, i.e. they have no resolvable sex difference and the sign is numerical noise.
`IKr` in particular reads 1.08, 0.86, 0.88 - the reviewer was right that the men/women values
(0.0051 vs 0.0059) are too close to support a claim.

## Two things this rules out

**It is not an artefact of the sex-specific baseline scaling.** `Jrel` has almost identical
Peirlinck factors in the two sexes (male 1.13/1.68/0.99, female 0.89/1.72/1.01) yet differs
~2x in identifiability. `INaCa` likewise (1.10/1.41/1.01 vs 1.07/1.38/0.99, ~1.9x). And female
`IKs` has a *lower* baseline, which should make it harder to see, yet it is better identified.

**It is not a generic advantage from the longer female action potential.** If more informative
samples in a fixed 0-600 ms window explained everything, nothing would favour men. `IKb` does,
consistently, at all three step sizes.

## What this does not rule out

Magnitudes are not stable: calmodulin reads 1.91, 3.60, 2.16 across the three step sizes. Only
the direction should be reported. The bounds also remain local and assume unbiased estimation,
and noise is absolute (1 mV) over a fixed window while female APs are ~55 ms longer, so part of
the female advantage may still be a duration effect - a physiological one, but it means the
finding is downstream of APD rather than independent of it.
