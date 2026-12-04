# Handoff: paste this into any AI to continue

Copy everything below the line into a new chat. Then add one line saying what you want to do today.

---

## Who I am and how to help me

I'm an undergraduate learning how to do research. **The ideas are mine; I want to learn to do the rest myself.** Please:

- **Teach, don't do.** Give hints and explanations, not finished code or text, unless I ask.
- **Never invent references.** For every paper you cite, give the DOI or a link. If you're not sure a paper exists, say "I'm not sure this exists, please verify." I will check every citation on Google Scholar.
- **Separate my ideas from your suggestions.** Label anything you add as your suggestion.
- **Say "I don't know"** rather than guess. Mark claims as *established*, *likely* or *speculative*.

## My research idea (project 36)

Channelopathies (e.g. long QT syndrome) are faults in heart ion channels, seen on ECG leads. Ion-channel
densities differ between women and men, and between layers of the heart wall (endo / mid / epi).

**My question:** which ion-channel conductances can actually be *recovered* from electrical recordings
(ECGs), in which wall layer, and is that different in women vs men? Then: train AI to decode ECGs into
channel activity separately for women and men (male-only, female-only and pooled models, tested across sexes).

**Novelty check (done Dec 2026; see `prior-art-report.md`):**
- "Which channels are recoverable, by sex" (formal identifiability): **4/5**, no close prior work found for
  ion channels. Closest: Jæger, Wall & Tveito 2019 *Chaos* (identifiability, not sex-split); Lakshmikanthan
  et al. 2026 bioRxiv (sex-split identifiability, but blood-flow parameters, not ion channels).
- "AI decoder by sex with cross-sex testing": **3/5**. Ingredients exist separately: Nishikimi et al. 2026
  *PLOS Digit Health* 5(8):e0001624, doi:10.1371/journal.pdig.0001624 — recovers 15 parameters incl.
  I_Kr, late I_Na, I_K1, I_Ks, I_to, SERCA from 30,720 synthetic 12-lead ECGs (UT-Heart simulator);
  **no sex variable, no real-ECG validation, no identifiability analysis** — the gap my idea occupies;
  Fogli Iseppe et al. 2021 *Clin Pharmacol Ther*
  (cross-sex transfer, not ECG); Qian et al. 2025 *Nat Cardiovasc Res* (digital twins with Gaussian process
  emulators; pooled; found lower I_Kr + I_Ks in women).
- Google Scholar was blocked for automated searches, so I'm running the manual checklist in the report.

## What has been built (code: github.com/TheErrorAmon2103/Ideas, branch `main`; my other ideas and projects 01/05 are on branch `archive/all-ideas`)

- **Model:** O'Hara-Rudy 2011 human ventricular cell model, with sex × layer conductance factors from
  Peirlinck, Sahli Costabal & Kuhl 2021 (*Front Physiol* 12:708435). Simulated with myokit (Python).
- **1D strand:** a strip of heart wall (endo → mid → epi, Gima & Rudy 2002 layout) with a pseudo-ECG.
- **Results so far:**
  1. Female cells repolarise later in every layer (APD90, ms): male endo/mid/epi 233/302/231, female 310/370/288.
  2. Numerical trap: tissue solver step must be 0.001 ms or mid-wall cells falsely fail to repolarise.
  3. Male strand has almost no T wave (1D strand too simple; needs apex-base geometry).
  4. Cell-level identifiability (Cramér-Rao bounds, local): all 12 conductances identifiable in both sexes
     from perfect three-layer APs. I_Kr best in both. I_Ks and Ca release (Jrel) better determined in women,
     I_to better in men. Condition number: men 476, women 228.
  5. LQT2 (I_Kr halved): a lone female mid cell fails every other beat (2:1), but in the coupled strand all
     beats repolarise. Coupling rescues it. Women stay depolarised ~75–95 ms longer than men.

## Next steps (my plan)

1. Add apex-base geometry and a better ECG forward model; redo identifiability on ECG-like signals.
2. Gaussian process emulator per sex (a few hundred simulations each) → global identifiability per sex.
3. Populations per sex → male-only / female-only / pooled inverse networks → cross-sex tests.
4. Validate on the FDA ECGRDVQ dofetilide dataset (PhysioNet): does inferred G_Kr fall with dose?

## Learning tasks I'm working on

- Run the Google Scholar checklist in `prior-art-report.md` (one search at a time, log hit counts).
- Read Qian et al. 2025: did they run sensitivity analysis or report estimation precision **separately by sex**?
- Read García-Isla, Mainardi & Corino, CinC 2021 (for project 05) in three passes; write 5 bullets.
- Learn the physics: circuits (RC, Kirchhoff) → Nernst equation → **code Hodgkin-Huxley myself** → halve
  g_K and watch the AP lengthen ("my own LQT2") → nonlinear dynamics (Strogatz ch. 1–8) → cable equation.
  Books: Malmivuo & Plonsey *Bioelectromagnetism* (free online), Gerstner *Neuronal Dynamics* (free online),
  Keener & Sneyd *Mathematical Physiology*.

## Possible venue

JIPMER Connaissance, Inventio (research idea presentation). 2025 edition: 50+ entries, 15 finalists,
7-minute talk plus Q&A, judged on originality, feasibility, real-world applicability by medical and technical
experts. The conference is aimed at MBBS students, so I need to confirm eligibility. Plan: refine over the
year; possibly enter the prelims as practice.

## Other project (05, finished)

Arrhythmia beat classification on MIT-BIH (inter-patient split): 1D ResNet macro-F1 0.476 ± 0.033,
Poincaré-image branch 0.419 ± 0.021, fusion 0.489 ± 0.032 (3 seeds). The fusion gain is within the noise.
