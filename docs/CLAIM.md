# Research claim and priority record

> **Draft — rewrite this in my own words before publishing or showing anyone.**
> The point of this document is a dated, specific statement of what I am claiming, so that
> priority is established by the date of the commit that adds it (and, better, by an OSF
> registration or preprint carrying the same text).

**Author:** Uchitha Siva
**ORCID:** [0009-0001-9513-4604](https://orcid.org/0009-0001-9513-4604)
**Affiliation:** JSS Academy of Higher Education and Research (JSS AHER), first-year MBBS
**Date of first written statement:** 4 December 2026
**Repository history begins:** see `git log` — first simulation commits November 2026

---

## The claim

Ion-channel conductances can be estimated from electrocardiograms using simulation-trained
models. This has been demonstrated (Nishikimi et al., *PLOS Digit Health* 2026;5(8):e0001624,
doi:10.1371/journal.pdig.0001624) with errors that vary roughly 16-fold across channels
(I_Kr 0.06 → SERCA 0.98). That work carries **no sex variable** and reports **no identifiability
analysis**, both stated by its authors as limitations.

Ion-channel densities differ between women and men and between layers of the ventricular wall.

**I claim that the question logically prior to any such decoder is unasked:**

> **Which ion-channel conductances are formally recoverable from a surface ECG, in which wall
> layer, and does the answer differ between women and men?**

And the specific sub-claims:

1. **Identifiability itself is sexed — for a subset of currents.** The precision with which a
   conductance can be recovered differs between male and female models, not merely the value of
   the conductance. *Narrowed 13 Dec 2026 after a step-size robustness check prompted by a
   reviewer (see [`step-robustness.md`](step-robustness.md)).* Repeating the analysis at 5%, 10%
   and 20% perturbation shows the difference holds — same direction at every step, and at least
   10% away from parity — for **calcium handling (calmodulin, J_rel, J_up, I_NaCa) and I_Ks,
   better in women, plus I_Kb, better in men**; I_NaK passes only marginally (1.17, 1.41, 1.10).
   It does **not** hold for **I_to, I_CaL, I_pCa, I_Kr, I_K1 and I_NaL**. The first five flip
   sign with step size; I_NaL keeps its sign but collapses to a 0.13% margin (2.0709, 1.0792,
   1.0013), so it is not claimed either. All six sit near a ratio of 1.0 and have no resolvable
   sex difference. Magnitudes are step-dependent (calmodulin reads 1.91, 3.60, 2.16), so only
   directions should be reported.

   *On credit, stated precisely.* The reviewer used I_Kr (0.0051 against 0.0059) to illustrate
   the worry, but that I_Kr shows no resolvable sex difference was already recorded in this
   document on 5 Dec 2026 (commit `e0d2bb2`), so it was not a new observation. What was new, and
   is hers, is the general question: whether **any** of the sex differences survive a change in
   how the parameters are perturbed. That had never been tested. The test then found two things
   neither of us knew — that magnitudes are unstable, and that five of thirteen parameters flip
   sign with step size. The error that needed correcting was mine: the abstract's blanket
   sentence "identifiability is itself sex-dependent" dropped a caveat this document had carried
   for eight days.
2. **Therefore some reported sex differences in channel estimates may be partly artefacts of
   measurement**, because an estimator that is sharper in one sex will produce systematically
   different distributions even from identical underlying biology.
3. **The ordering is predictable from the physiology.** *Partly falsified by my own corrected
   model on 5 Dec 2026, and recorded here rather than rewritten.* The first half stands: women's
   longer action potentials do give slow currents (I_Ks) and calcium handling better joint
   precision. **The second half — "men's more prominent epicardial notch exposes I_to" — is wrong.**
   After correcting a conductance-table error (Peirlinck's I_pCa row had been applied to I_CaL),
   I_to is better identified in **women** (0.0282) than men (0.0376). The direction reversed.
   What replaces it: the female advantage in calcium release is a **decoupling** effect, not a
   sensitivity one — the female AP sees J_rel *less* well in isolation (0.0349 vs 0.0250) and better
   jointly (0.137 vs 0.383), because it is far less confounded with I_NaL and I_Ks.

## Evidence as of this date (single-cell level; see README findings 1–5)

From three-layer action potentials sampled at 500 Hz with 1 mV noise, all 13 conductances are
locally identifiable in both sexes, but **with sex-dependent precision**. Two caveats stated up
front: this is an upper bound under a generous and *independent*-noise assumption, and the worst
parameter triples ({I_NaL, I_Ks, J_up} at γ = 12.3 in men, {I_NaL, I_Ks, J_rel} at γ = 13.1 in
women) now fall inside the γ > 10–15 band Brun 2001 calls practically non-identifiable.

| Cramér-Rao SD of log(conductance) | Men | Women |
|---|---|---|
| Condition number of sensitivity matrix | 1009 | **612** |
| I_Ks | 0.158 | **0.108** |
| J_rel (Ca release) | 0.383 | **0.137** |
| CMDN (Ca buffering) | 0.542 | **0.151** |
| I_to | 0.0376 | **0.0282** |
| I_Kr (best in both, no resolvable sex difference) | 0.0051 | 0.0059 |

*Superseded values: an earlier version of this document reported 476/228, I_Ks 0.11/0.06,
J_rel 0.23/0.07 and I_to 0.018/0.041 from a 12-parameter run in which Peirlinck's I_pCa scaling had
been wrongly applied to I_CaL. Those numbers are withdrawn. The sex direction survived for the
condition number, I_Ks, J_rel and CMDN; it reversed for I_to and became unresolvable for I_Kr.*

## Pre-registered predictions (stated before the work is done)

1. Projecting from action potentials to an ECG will **lose** identifiability for most conductances,
   and the loss will be **unequal between the sexes**.
2. The sex ordering above (I_Ks and Ca-release better in women; I_to better in men) will **survive**
   the projection to the ECG for at least I_Ks.
3. On the FDA ECGRDVQ dofetilide data, inferred G_Kr will fall with drug concentration while other
   conductances stay approximately flat, with placebo as negative control — and the confidence
   interval on inferred G_Kr will be **narrower in women** than in men.

4. **The electrical and mechanical signals are complementary, not redundant, and the gap is
   calcium.** The two worst-identified parameters in this project's own results are the two that
   carry no transmembrane charge: J_rel (SR release, male CR-SD 0.227 / female 0.066) and CMDN
   (calcium buffering, 0.263 / 0.137). Every well-identified parameter is a current. An action
   potential can only see calcium to the extent that calcium moves charge across the membrane, so
   intracellular calcium *handling* is close to invisible to voltage. Contraction, by contrast, is
   driven by the cytosolic calcium transient directly. I predict that **J_rel and CMDN are more
   identifiable from a mechanical observable (wall strain, pressure-volume) than from an ECG, that
   the ordering is therefore roughly inverted between the two observations, and that a joint
   electromechanical observation identifies both sets where neither observation alone does.**
   Lakshmikanthan et al. 2026 is the hinge: their reduced-order model represents the entire calcium
   transient as a single lumped contractility scalar c_W, and asks only whether c_W is recoverable
   from haemodynamic data. The map (I_CaL, J_rel, J_up, I_NaCa, CMDN) -> c_W is therefore the
   missing link, and whether it is invertible has not been asked.
   *Status: untested. Prior art NOT yet searched — this must be checked before the claim is made
   anywhere public. Requires a mechanical model this project does not have. Recorded here for date
   only; deliberately excluded from the December 2026 abstract.*

Prediction 3 is the falsifiable clinical test. If inferred G_Kr does not track dose, the approach fails.

## What is mine and what is not

- **Mine, and dated by my own first written statement of it (November 2026), verbatim:**
  > "Electrical activity in channelopathies can be mapped by electrodes right, like leads, now I
  > want to use ai to decipher these readings differing in men and women but also **the locations of
  > these channels** will help us **pinpoint which channels** have more wirey electrical activity
  > **in women compared to men**."

  Three of the four elements of the present claim are in that sentence, before any literature search
  was run: **channel by channel** ("pinpoint which channels"), **by wall layer** ("the locations of
  these channels") and **by sex** ("in women compared to men"). The layer dimension in particular is
  not an obvious thing to ask for and it is load-bearing — the whole analysis observes all three
  layers. Sub-claims 1–3 are also mine.

- **The reframe, which came out of the prior-art work rather than from me:** the term
  *identifiability*, and the shift from *"use AI to decipher these readings"* (performing the
  decoding — Nishikimi's published ground) to *"ask first whether each conductance is recoverable at
  all, and whether recoverability itself differs by sex"* (the unoccupied question). My original
  instinct already contained the premise, since "pinpoint **which** channels" presupposes that some
  may be recoverable and others not — that is identifiability in ordinary language. What I did not
  have was the word, the formal machinery, or the knowledge that it was an unasked question with its
  own literature. **The target was mine; the framing came from the analysis.** Stated this way
  deliberately: an inflated version would make the AI-assistance disclosure below dishonest, and
  that disclosure is part of what protects this claim.
- **Not mine, and cited as prior art:** the identifiability machinery (Jæger, Wall & Tveito 2019,
  *Chaos*, doi:10.1063/1.5087629); the sex × layer conductance table (Peirlinck, Sahli Costabal &
  Kuhl 2021, *Front Physiol* 12:708435); the ORd cell model (O'Hara et al. 2011); the ECG-to-
  conductance decoder (Nishikimi et al. 2026); cross-sex transfer design (Fogli Iseppe et al. 2021);
  sex-split identifiability applied to haemodynamics, not ion channels (Lakshmikanthan et al. 2026,
  bioRxiv doi:10.64898/2026.09.17.752488).
- **Assistance:** simulations and prior-art searching were carried out with AI assistance; the
  research question, direction and claims are mine. Full prior-art report in `prior-art-report.md`.

## How to describe this without overclaiming

Getting this wrong is the fastest way to lose credibility with anyone who knows the field, because
the inverse problem of electrocardiography is roughly 170 years old (Helmholtz 1853 established that
surface potentials do not uniquely determine internal sources) and ECG imaging is an entire subfield.

**Never say:**
- *"Working backwards from an ECG to ion channels is my idea."* It is published — Nishikimi et al.
  2026 trained a 1D-CNN on 30,720 synthetic 12-lead ECGs and recovered 15 parameters (I_Kr MAE 0.06,
  I_Ks 0.14, I_to 0.40, SERCA 0.98). Several other groups are in this space: Qian et al. built 3,461
  cardiac digital twins; Camps, Holmes et al. (CinC 2025) put a **sex-specific** ToR-ORd forward
  model inside an SMC-ABC inverse.
- *"The identifiability method has only been used on blood parameters."* Lakshmikanthan 2026 is the
  sex-split-on-haemodynamics paper, but **Jæger, Wall & Tveito 2019 did conductance identifiability
  in cardiac cells** (single cell, no sex, no ECG). Those are two separate caps on two separate
  claims.
- *"Nobody has combined sex with the inverse."* Camps/Holmes did, for conduction speeds and APD
  gradients in three subjects. What nobody has done is ask about **identifiability**.

**Always say, in this order** — cite the inversion first, then state what you add:

> People are already working backwards from an ECG to ion-channel conductances. I am asking the
> question that comes before that: whether a given conductance is recoverable **in principle**, or
> whether two conductances are confounded such that no decoder could separate them — and whether
> the answer differs between women and men.

The claim is **sex-split identifiability of ventricular ion-channel conductances**, not ECG
inversion. It is stronger ground for three reasons: the inverse space is crowded and this one is
empty; identifiability is logically prior, so it answers the question Nishikimi's own authors list
as a limitation rather than competing with their result; and it is achievable without a compute
cluster, which the inverse is not.

## Priority steps taken

- [ ] This document committed to a dated repository
- [ ] OSF project registered (osf.io) — gives a citable DOI and a fixed date
- [ ] Repository made public
- [ ] Conference abstract submitted (dated, named, public)
- [ ] Preprint posted once the AP→ECG result exists
