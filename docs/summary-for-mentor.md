# Can an ECG tell us which ion channel is faulty — and does the answer differ between men and women?

**Uchitha Siva, first-year MBBS, JSS Academy of Higher Education and Research (JSS AHER).**
ORCID [0009-0001-9513-4604](https://orcid.org/0009-0001-9513-4604). Computational project, Nov–Dec 2026.
Code and full prior-art report: github.com/TheErrorAmon2103/Ideas

---

## The question

You can read high potassium off an ECG from peaked T waves. Several groups are now trying to go
much further — working backwards from an ECG to *which ion channel* is abnormal, using computer
models of the heart trained on simulated ECGs. One such decoder was published this year
(Nishikimi et al., *PLOS Digital Health* 2026).

**My question is the one that comes before that.** Before you train anything to read channels off an
ECG, you have to ask whether the ECG *contains enough information to tell those channels apart in
the first place*. Two different channels can change an ECG in nearly the same way, in which case no
method — however clever — can separate them. This is called **identifiability**, and it is a
property of the measurement, not of the algorithm.

Women and men have measurably different ion-channel densities in the ventricular wall. So:

> **Which ion-channel conductances are formally recoverable from a surface ECG, in which layer of
> the wall, and does the answer differ between women and men?**

## Why it matters clinically

Women are at higher risk of drug-induced long QT and torsades. Peirlinck et al. (*Front Physiol*
2021) calculated that the critical concentration of dofetilide is **seven times lower in women than
in men**. If our *ability to measure* a channel is also sex-dependent — not just the channel itself
— then some reported sex differences in channel estimates may be partly artefacts of measurement
rather than biology. That has not been checked.

## What I did

- Used a standard, published model of a human ventricular heart cell (O'Hara–Rudy 2011), with a
  published table of sex- and wall-layer-specific channel densities (Peirlinck 2021, derived from
  mRNA expression in 20 human hearts, Gaborit 2010).
- Simulated the action potential of all three wall layers (inner, middle, outer) for a male and a
  female parameterisation.
- Changed each of 13 channel/transporter parameters slightly, measured how much the action potential
  moved, and computed how precisely each parameter could be recovered — **separately for each sex**.
  (Standard statistical machinery: sensitivity matrix, Fisher information, Cramér–Rao bounds,
  Brun collinearity index. The maths is domain-general, not cardiac.)

## What I found

Action potential duration (APD90, ms) — women longer in every layer, as expected clinically:

| | inner (endo) | middle (mid) | outer (epi) |
|---|---|---|---|
| Male | 245.9 | 287.1 | 236.6 |
| Female | 302.3 | 342.8 | 280.9 |

Precision with which each parameter can be recovered (lower = better determined):

| | Men | Women | |
|---|---|---|---|
| Overall conditioning | 1009 | **612** | better determined in women |
| I_Kr (rapid K⁺) | 0.0051 | 0.0059 | best in both, by far; **no resolvable sex difference** |
| I_Ks (slow K⁺) | 0.158 | **0.108** | better in women |
| Calcium release (RyR) | 0.383 | **0.137** | better in women, 2.8× |
| Calcium buffering | 0.542 | **0.151** | better in women, 3.6× |

**The most interesting result, and the one I would most like checked.** The female advantage for
calcium release is *not* because the female action potential shows calcium release more strongly —
in isolation it shows it slightly *less* well (0.0349 vs 0.0250). The advantage comes entirely from
calcium release being **less confounded with other currents** in women (a factor of 3.9 lost to
confounding, versus 15.3 in men). My hypothesis is that the longer female action potential separates
calcium release in time from the late repolarising currents, whereas the shorter male action
potential makes them overlap and therefore indistinguishable. **This is testable** — artificially
lengthen the male action potential and see whether the confounding falls.

## What I am *not* claiming

- This is an **upper bound**, not a prediction about real recordings. It assumes perfect three-layer
  action potentials with 1 mV independent noise. Real ECG noise is correlated, which means the real
  figure is worse. I have not yet done the ECG-level analysis.
- It is a **local** analysis at one operating point per sex, for one cell model and one density table.
- No patient data has been used. Nothing here is validated against real recordings yet.
- The worst parameter triples now exceed the conventional threshold for practical
  non-identifiability, so "everything is identifiable" would be too strong a statement.

## What I would like checked

1. **Is the direction physiologically plausible?** Women's action potentials longer in every layer,
   middle layer longest in both sexes.
2. **Does one specific result look wrong?** I found the transient outward current (I_to) is better
   determined in women. I had predicted the opposite, on the grounds that men have a more prominent
   epicardial notch. I corrected a table error on 5 Dec that reversed this result, and I do not have
   the physiological intuition to judge which way it should go.
3. **Is there anyone here who works on parameter estimation or inverse problems?** The statistical
   half of this needs no cardiac knowledge at all and I would value a methods review.

## Honesty note

Simulations and literature searching were done with AI assistance. The research question, the
direction and the claims are mine. On 5 December 2026 I found and corrected a significant error in my
own conductance table — a published scaling factor applied to the wrong current — which changed every
number above and forced me to withdraw three earlier claims. Those retractions are recorded in the
repository rather than quietly removed.
