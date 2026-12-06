# Inventio abstract — scaffold

**Event:** Inventio, Research Idea Presentation, Connaissance 9.0, JIPMER.
**Deadline:** 14 December 2026. **Presented:** 14 February 2027, APJ Board Room.
**Theme:** *Beyond the Prescription: Reimagining Personalized Care Across the Healthcare Continuum.*
**Category:** Technique/Method (the brochure lists "Research methods" under it).

**Part B limit: 500 words.** Part A (title, name, institute, contact, email) is submitted
separately. Pictures, flow charts and tables are allowed.

## Three rules that disqualify or sink you

1. **Part B must be anonymous.** No name, no institute, no email, no phone. The brochure says
   abstracts containing them "will be disqualified from screening." Do not paste the CLAIM.md
   header into Part B.
2. **The analysis is at the level of the action potential, not the ECG.** Say "action potential"
   where that is what was simulated. The ECG claim is an *upper bound* argument: an ECG is a lossy
   projection of the AP, so no ECG method can beat the AP-level bound. Claiming ECG-level results
   would be false — that stage is not built.
3. **Do not claim that inferring channels from an ECG is a new idea.** It is not. Helmholtz posed
   the inverse problem of electrocardiography in 1853; Nishikimi 2026 infers conductances from
   ECGs. What is defensible is narrower — see Novelty below.

## Scored criteria (what the judges mark)

Problem identification · Originality · **Feasibility** · **Novelty** · Quality of presentation ·
**Response to questioning** (7 of the 15 presentation minutes are questions — nearly half).

Note that Experimental Design is *not* scored here, so the I_pCa correction and the retractions
earn no direct marks. They are ammunition for Response to Questioning.

---

## Word budget (500 total)

| Sub-heading | Words | What the judge wants |
|---|---|---|
| Title | ~15 | the idea, not the method |
| Background | 80 | why this problem exists and who it hurts |
| Objective | 40 | one sentence, answerable |
| Idea | 90 | the actual proposal, concretely |
| Novelty | 70 | what is new *and not more* |
| Application and Expected Outcome | 80 | who benefits, how, how you'd know |
| Implementation Strategy | 90 | the feasibility answer |
| Conclusion | 35 | one claim, no new content |

---

## Background (~80 words)

*Prompt:* What goes wrong today, and for whom?

Material you have:
- LQTS subtypes are managed differently — beta-blockade effective in LQT1, late-sodium block
  (mexiletine) for LQT3. Getting the subtype wrong changes the prescription.
- Genetic testing is slow, costly, and unavailable in much of the world. An ECG is universal.
- Repolarisation differs by sex; women carry higher drug-induced torsades risk. Most cardiac
  models are not sex-specific.

*Trap:* don't spend words on how the heart works. Spend them on the gap.

**Write here:**

## Objective (~40 words)

*Prompt:* One question, phrased so it has an answer.

Yours, in substance: can individual ion-channel conductances be recovered from the cardiac
electrical signal, how precisely, channel by channel — and does the answer differ between men and
women?

*Trap:* "to study sex differences in cardiac electrophysiology" is not an objective. Too broad,
and not yours.

**Write here:**

## Idea (~90 words)

*Prompt:* What exactly are you proposing to do?

The move that makes this yours: **ask the identifiability question before building the inference
method.** Rather than training a model to guess channels from ECGs and hoping, first compute what
is recoverable *in principle* — per channel, per sex — and let that decide where effort goes.

Mention: sex-specific forward model (O'Hara-Rudy with Peirlinck sex x layer scaling), sensitivity
matrix, Fisher information, Cramer-Rao bounds, collinearity.

*Trap:* this section is the idea, not the results. Results go under Expected Outcome.

**Write here:**

## Novelty (~70 words)

*Prompt:* What is new, stated so narrowly that it survives a hostile reviewer?

**Not** novel: inverse inference of channels from ECGs (Helmholtz 1853; Nishikimi 2026); using
sex-specific models (Yang & Clancy 2012; Peirlinck 2021); identifiability analysis of cardiac
models (Jaeger 2019).

**Defensible as new:** doing a formal per-channel identifiability analysis *separately for male and
female* models, with Cramer-Rao bounds, and asking which channel pairs are mutually confounded —
then reading the answer against clinical subtypes. The LQT1-versus-LQT3 result is the sharp end.

*Trap:* one overclaim here and you lose Response to Questioning too, because the first question
will be "how is this different from Nishikimi?" Know that answer cold.

**Write here:**

## Application and Expected Outcome (~80 words)

*Prompt:* Who benefits, and what would you actually be able to do?

Material:
- I_Kr is the best-determined of all 13 parameters (CR-SD 0.0051 in men), ~106x better than the
  worst. I_Kr is the LQT2 channel and the drug-safety channel — so the clinically most important
  current is the most readable. This is the strongest feasibility sentence you have.
- LQT1 vs LQT3 is the most confounded pair (collinearity 7.5 in men, 9.3 in women) — i.e. exactly
  the two subtypes treated differently are the hardest to separate. State it as a quantified
  design requirement, not a defeat: it tells you the single-beat AP is insufficient and what to
  add (varied pacing rates, selective block).
- Sex changes the answer: the problem is better conditioned in women (611.8) than men (1009.2).

*Trap:* don't promise bedside use. Promise a decision about what is worth building.

**Write here:**

## Implementation Strategy (~90 words)

*Prompt:* The brochure says "the idea must be practically achievable." Prove it.

This is your strongest section and most entrants cannot write it, because you have already done
the first stages on a laptop with no funding:
- Done: sex-specific forward model; the 13-parameter identifiability analysis in both sexes;
  transmural strand with pseudo-ECG; LQT1/2/3 simulated.
- Next: emulator per sex, population sampling, inverse network trained male-only / female-only /
  pooled with cross-sex transfer testing.
- Validation: FDA ECGRDVQ, open data. Pre-registered prediction — inferred I_Kr falls with
  dofetilide dose, other conductances stay flat, placebo as negative control.
- Cost: open-source (myokit), public datasets, no funding, no wet lab.

*Trap:* don't list seven stages and leave the reader unsure which are done. Say so explicitly.

**Write here:**

## Conclusion (~35 words)

*Prompt:* One sentence of claim, one of consequence. No new facts.

**Write here:**

---

## Before submitting

- [ ] Part B contains no name, institute, email or phone
- [ ] Every number re-checked against results/ on the day you submit
- [ ] "Action potential" used where the AP was what was simulated
- [ ] Nothing claimed about ECG-level inference that has not been computed
- [ ] Word count of Part B <= 500
- [ ] Proforma downloaded from the brochure link and used
