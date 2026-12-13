# Abstract drafts — Connaissance 9.0, deadline 14 December 2026

> **These are drafts in Claude's words, not yours.** Rewrite them in your own voice before
> submitting. Seven of Inventio's fifteen presentation minutes are judges' questions; prose you
> did not write is prose you cannot defend. Every number below was recomputed from
> `results/` on 13 December 2026.
>
> **Part B must contain no name, institute, email or phone.** Identifying information in Part B
> is grounds for disqualification. Author details go in Part A only.

---

# Option A — INVENTIO (Research Idea Presentation, Part B limit 500 words)

## Title

Before decoding the ECG: which cardiac ion channels are recoverable, and does the answer differ
between women and men?

## Background

Long QT syndrome subtypes are managed differently: beta-blockade is effective in LQT1, whereas
LQT3 responds to late-sodium blockade. Distinguishing them currently requires genetic testing,
which is slow, costly and often unavailable. An ECG is universal and nearly free. Recent work has shown that ion-channel conductances can be estimated from
ECGs using simulation-trained models, but with errors varying roughly sixteen-fold across channels
and with no sex variable. Channel expression and drug-induced arrhythmia risk both differ between
women and men.

## Objective

To determine, channel by channel and separately in male and female ventricular models, which
ion-channel conductances are formally recoverable from the cardiac electrical signal, with what
precision, and which channels are mutually indistinguishable.

## Idea

Ask the identifiability question before building any decoder. Rather than training an inverse
model and hoping, compute what is recoverable in principle. Sex-specific
three-layer forward models (O'Hara-Rudy with Peirlinck sex-by-layer scaling) generate action
potentials; the sensitivity of the waveform to each conductance yields a Fisher information
matrix, from which Cramer-Rao bounds and collinearity indices follow. The output is a per-channel,
per-sex precision ceiling no inference method can exceed, and a map of which channel pairs cannot
be separated.

## Novelty

Inverse inference of conductances from ECGs is established, and sex-specific cardiac models exist.
What is new is treating identifiability itself as the object of study and asking whether it is
sexed: a formal per-channel analysis run separately in male and female models, with Cramer-Rao
bounds and pairwise collinearity, then read against clinical LQTS subtypes. Published decoders
report no identifiability analysis and carry no sex variable.

## Application and expected outcome

All thirteen conductances proved locally identifiable from three-layer action potentials at 500 Hz
with 1 mV noise, but precision spans 106-fold in men and 61-fold in women. I_Kr, the LQT2 and
drug-safety channel, is best determined in both sexes at roughly half a percent, so the clinically
most important current is the most readable. The inverse problem is better conditioned in women
(612) than men (1009). Critically, I_Ks and late I_Na are the most confounded pair (collinearity
7.5 in men, 9.3 in women) - that is, LQT1 and LQT3, the two subtypes treated differently.

## Implementation strategy

All work so far has run on a personal computer with open-source tools and no funding.
Completed: the forward model, the thirteen-parameter analysis in both sexes, a transmural strand
with pseudo-ECG, and LQT1-3 simulated.
Next: per-sex emulators, population sampling, and inverse networks trained male-only, female-only
and pooled, tested for cross-sex transfer. Validation will use the public FDA ECGRDVQ dataset,
with the pre-registered prediction that inferred G_Kr falls with dofetilide dose while other
conductances stay flat.

## Conclusion

Asking what is recoverable before asking how to recover it turns a modelling ambition into a
quantified design specification - and that specification is not the same for women and men.

---

# Option B — RESEARCH PRESENTATION (Part B limit 300 words)

## Title

Sex-specific identifiability of ventricular ion-channel conductances: an upper bound on what any
ECG-based method can recover

## Background

Ion-channel conductances can be estimated from ECGs by simulation-trained models, but published
decoders report no identifiability analysis and include no sex variable. Channel expression
differs between women and men, and LQTS subtypes are managed differently, so knowing which
conductances are recoverable - and whether that differs by sex - determines what any such method
can achieve.

## Objectives

To quantify, per channel and separately in male and female models, the precision with which
ventricular conductances can be recovered from the action potential, and to identify which
channels are mutually confounded.

## Methods

Sex-specific three-layer models (O'Hara-Rudy with Peirlinck sex-by-layer scaling) were paced to
steady state at 1 Hz. Thirteen conductances were each perturbed by 10%, giving a sensitivity
matrix over a 900-sample feature vector (endocardial, mid-myocardial and epicardial action
potentials, 500 Hz, 0-600 ms). Cramer-Rao bounds were computed at 1 mV independent noise, with
singular-value decomposition and Brun collinearity indices.

## Results

All thirteen conductances were locally identifiable in both sexes, with precision spanning
106-fold in men and 61-fold in women. I_Kr was best determined in both (Cramer-Rao SD of
log-conductance 0.0051 men, 0.0059 women). The problem was better conditioned in women (611.8)
than men (1009.2). I_Ks and late I_Na formed the most confounded pair (gamma 7.49 men, 9.33
women), corresponding to LQT1 and LQT3. I_pCa carried the largest sex-by-layer factor yet the
smallest sensitivity.

## Conclusion

Identifiability is itself sex-dependent. Because an ECG is a lossy projection of these action
potentials, these bounds cap what any ECG-based inference method can achieve, and the two LQTS
subtypes treated differently are the hardest to separate.
