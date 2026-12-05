# Making this clinically relevant

5 Dec 2026. Identifiability is a measurement-theory result, so it sits upstream of clinical action.
These are the routes from "which conductances are recoverable" to "this matters for a patient",
ranked by return per unit effort. Routes 1–3 need no new simulation.

## 1. Long QT subtype discrimination — the strongest hook, and it is free

LQT1, LQT2 and LQT3 are caused by different currents (I_Ks, I_Kr, late I_Na) and **are managed
differently** — beta-blockade is most effective in LQT1, while LQT3 responds less well and late-
sodium-current block (mexiletine) is used instead. So confusing LQT1 with LQT3 is a
treatment-relevant error, not a cosmetic one. Genetic testing is the reference standard but is slow,
costly, and leaves a substantial minority of clinically definite cases genotype-negative.

Pairwise Brun collinearity index between the three subtype currents, computed from the existing
sensitivity matrices (`analyse_lqt.py`, no new simulation):

| Pair | Male γ | Female γ |
|---|---|---|
| **LQT1 (I_Ks) vs LQT3 (I_NaL)** | **7.49** | **9.33** |
| LQT1 (I_Ks) vs LQT2 (I_Kr) | 5.15 | 5.44 |
| LQT2 (I_Kr) vs LQT3 (I_NaL) | 4.80 | 5.23 |

**The result:** I_Ks and I_NaL are markedly more confounded with each other than either is with
I_Kr, and in women the pair reaches 9.33 — effectively at the γ > 10 threshold Brun 2001 calls
practically non-identifiable. Consistent with this, the single worst *triple* in both sexes is
{I_NaL, I_Ks, J_rel} (γ = 12.3 male, 13.1 female).

So the clinical statement is:

> **LQT2 should be the easy one to read off an electrical recording** — I_Kr is the best-determined
> conductance in both sexes by a wide margin (0.0051 / 0.0059) and the least confounded with the
> others. **Separating LQT1 from LQT3 is the hard problem**, and the difficulty is not technical but
> structural: the two currents shape repolarisation in nearly parallel ways, so no method can
> cleanly separate their magnitudes from this observation. The problem is worse in women.

**Three caveats that must be stated with it.**
1. **Identifiability of a conductance is not the same as classifying a genotype.** A classifier might
   separate LQT1 from LQT3 using features that never require recovering each conductance
   separately — T-wave morphology, for instance. The defensible claim is narrower: *quantifying how
   much each of I_Ks and I_NaL is reduced* is structurally hard. Binary subtype classification may
   still be achievable.
2. This is from three-layer action potentials, which is an upper bound. The ECG case is worse.
3. **There is existing clinical literature on distinguishing LQTS subtypes from T-wave morphology**
   (the classic is believed to be Zhang et al., *Circulation* 2000, on ST-T patterns identifying
   genotypes). **This has NOT been verified in this project — find and read it before making any
   claim in this area.** If it reports that LQT1 and LQT3 are the harder pair to separate clinically,
   that is strong converging evidence and should be cited prominently. If it reports the opposite,
   that is a finding to explain, not to hide.

## 2. Error bars for the diagnostics other people are building — free, framing only

Groups are building ECG→conductance decoders now (Nishikimi 2026 and others). None reports how much
to trust a per-channel estimate. Your Cramér-Rao bounds *are* that number: an inferred 30% reduction
in I_Ks carries an irreducible uncertainty of roughly ±16% (men) or ±11% (women) even under perfect
measurement conditions.

Framing: **no diagnostic should be deployed without knowing which of its outputs are meaningful.**
That is a regulatory-grade argument and it costs nothing to make — the numbers already exist.

## 3. Sex-biased diagnosis — free, and already sub-claim 2 in CLAIM.md

If an estimator is intrinsically sharper in one sex, it produces systematically different
distributions *from identical underlying biology*. Deploy such a decoder and one sex receives
noisier estimates, hence a different false-positive and false-negative rate. That is algorithmic
bias arising from measurement physics rather than from training data, which is the harder kind to
detect and the kind no amount of data balancing fixes.

This is the most policy-relevant framing available, it connects to the FDA's stated interest in sex
as an independent biological variable in cardiac drug safety, and it follows directly from the
condition numbers (1009 male vs 612 female).

## 4. Drug safety and the regulatory pathway — needs one verification

The FDA-endorsed CiPA paradigm for drug proarrhythmia assessment uses in-silico cardiac models, and
the CiPA model is **believed** to be a modified O'Hara-Rudy (Dutta et al. 2017) — the same base model
used here. **Verify this before relying on it.** If it holds, the argument is direct: a
regulator-endorsed in-silico pipeline inherits whatever sex-dependent reliability the underlying
identifiability has, and nobody has measured it.

Peirlinck 2021's own conclusion is the supporting quote: their results "emphasize the importance of
including sex as an independent biological variable in risk assessment during drug development", and
they put the critical dofetilide concentration seven times lower in women.

## 5. Actionable advice to people designing studies — cheap, needs one run

Identifiability analysis answers *what should we measure*, which is a practical output. Two concrete
recommendations already follow:

- **Do not record at a single fixed pacing rate.** Jæger 2019 §III show varied stimulation raises
  identifiability, and I_Ks — rate-dependent, and the second-worst parameter here — is exactly what
  it should help. Testing this needs one run and converts a methods observation into a recommendation.
- **A protocol that includes a specific channel block separates the confounded pairs**, because the
  compensating combinations differ between conditions. ECGRDVQ contains four such drugs.

## What belongs in the December abstract

Routes **2 and 3** only — both are framing and cost nothing. Route **1** is the strongest hook but
requires reading the LQTS T-wave literature first (caveat 3), so it belongs in the February
presentation rather than the abstract. Do not claim route 1 before that reading is done.
