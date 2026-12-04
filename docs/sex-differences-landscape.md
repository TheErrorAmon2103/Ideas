# Sex differences across channelopathies: a landscape for idea generation

Working document. Started 4 Dec 2026. Purpose: map what is known about sex differences in cardiac,
neurological and muscular channelopathies, to find where my "which channel, in whom, readable from
what signal" question transfers.

**Status key:** *established* = consistent human data · *likely* = animal/mechanistic + some human ·
*open* = hypothesis or conflicting data · *gap* = nobody seems to have asked.

---

## 1. Cardiac channelopathies

### What is established

| Syndrome | Sex pattern | Notes |
|---|---|---|
| **LQT1** (I_Ks loss) | Women higher event risk in adulthood | Events often triggered by exercise/swimming |
| **LQT2** (I_Kr loss) | **Women markedly higher arrhythmic risk** | Highest-risk group; postpartum peak |
| **LQT3** (late I_Na gain) | Male risk relatively higher in childhood; evens or reverses later | Events at rest/sleep |
| **Brugada** | **70–80% of clinically affected are men**; much higher SCD risk in men | Same mutations, far fewer female phenotypes |
| **CPVT** | No consistent sex difference; no sex-specific guidance | Early reports of male RYR2 risk not confirmed |

Two anchors worth memorising:
- **Sex-specific QTc thresholds exist in practice:** ~470 ms (men), ~480 ms (women).
- **The difference appears at puberty:** boys' QT *shortens*, girls' does not. Before puberty the sexes
  are similar. This is the single strongest argument that hormones, not just genes, drive it.

### The leading mechanistic story (*likely*, not settled)

Women have lower **repolarisation reserve**: less repolarising K⁺ current, so the ventricle is slower to
reset. Same fact, opposite consequences:
- **Protects against Brugada**, whose phenotype needs a strong transient outward current (I_to) to unmask
  ST elevation. Men have more I_to.
- **Exposes to LQTS and drug-induced torsades**, because there is less spare capacity when I_Kr is lost.

### Hormone effects (mostly rabbit + in-vitro)

| Hormone | Net effect on QT | Documented mechanisms |
|---|---|---|
| **Estradiol** | Prolongs | Directly inhibits hERG (I_Kr); downregulates KCNE1; upregulates KCNE2 (indirectly lowers I_Kr). **Conflict:** also reported to *increase* I_Kr by improving hERG membrane trafficking |
| **Progesterone** | Shortens | Protective in LQT2 rabbits |
| **Testosterone** | Shortens | Upregulates Kv7.1 mRNA (↑I_Ks); ↑I_Kr and ↑I_K1 in rabbit myocytes |

The estrogen/I_Kr conflict (direct block vs improved trafficking) is **unresolved** and is a good thing to
know before any Q&A — it is the obvious "but isn't the literature contradictory?" question.

### Transgenic rabbit evidence (why rabbits, not mice)

Mice beat ~600/min and barely use I_Kr/I_Ks, so they are a poor repolarisation model. Transgenic rabbits
expressing dominant-negative HERG (LQT2) show QT prolongation, spontaneous polymorphic VT and sudden
death; LQT1 rabbits (I_Ks eliminated) show **no spontaneous arrhythmias**. That asymmetry mirrors humans
and is the cleanest animal demonstration that *which* channel fails matters more than *how much* QT
lengthens.

### Where my project sits

Everything above describes **differences in outcome**. My question is one layer earlier:
**does the recoverability of each channel from the recorded signal differ by sex?** If the estimator is
sharper in one sex, some reported "sex differences in channel X" may be partly an artefact of measurement.
Nobody appears to have asked this (see `prior-art-report.md`, score 4/5).

---

## 2. Neurological channelopathies

### Dravet syndrome (SCN1A, Na_v1.1)

The mechanism worth knowing: Na_v1.1 loss hits **inhibitory interneurons** hardest, so the network loses
its brakes. This is why sodium-channel-blocking antiepileptics make Dravet *worse* — the clearest existing
example of "you must know which channel in which cell type", which is the shape of my question.

Sex findings are **mouse-dominated and direction-dependent on age and readout**:
- Juvenile females: higher mortality, lower febrile seizure threshold.
- Adult males: more frequent and longer spontaneous seizures on video-EEG.
- Adult females: more hyperactive.
- Males more prone to cardiac arrhythmia, tied to sex differences in cardiac mitochondrial respiration/ROS —
  proposed as a SUDEP mechanism.
- Human data are thin; one preprint cites more SUDEP/status epilepticus in female DS patients (secondary
  citation — **verify before using**).

**Gap:** no human study found linking sex hormones to Na_v1.1 channelopathy expression.

### Migraine

Two different things that must not be conflated:
- **Familial hemiplegic migraine** = a true channelopathy. FHM1 *CACNA1A* (Ca_v2.1), FHM2 *ATP1A2*
  (Na⁺/K⁺ pump), FHM3 *SCN1A* — the same gene as Dravet. A 2026 three-generation family report describes a
  **symptomatic female proband with asymptomatic male carriers**; the authors state sex-related penetrance
  is unclear.
- **Common/primary migraine** = ~3:1 female, but it is *not* a simple channelopathy. Cortical spreading
  depression (a slow depolarisation wave, modelled with reaction–diffusion equations — same maths family as
  my cardiac strand) plus vascular, inflammatory and CGRP mechanisms.

**My specific interest is primary migraine**, which is where the sex difference is largest and the
channel story weakest. That is a risk (harder to model) and an opportunity (less occupied).

### Catamenial epilepsy

Seizure frequency tracking the menstrual cycle is well recognised clinically — the strongest everyday
evidence that hormones modulate neuronal excitability. Worth citing as the bridge between the cardiac
hormone data and the neurological gap.

---

## 3. Muscular channelopathies

Mostly **skeletal** muscle; smooth-muscle channelopathies are a much smaller literature.

| Condition | Channel | Sex pattern |
|---|---|---|
| **Thyrotoxic periodic paralysis** | K⁺ handling, secondary to thyrotoxicosis | **Strongly male** (especially East Asian males) — striking, because the underlying thyrotoxicosis is far commoner in women |
| **Hypokalaemic periodic paralysis** | Ca_v1.1 (*CACNA1S*), Na_v1.4 (*SCN4A*) | Reported **more severe in men**; penetrance lower in women |
| **Hyperkalaemic PP / paramyotonia** | Na_v1.4 | No clear human sex data found |
| **Non-dystrophic myotonias** | CLCN1 (Cl⁻), SCN4A | **Gap** — no clear human sex data found |

Animal data point the same way: in a Ca_v1.1-R528H hypoPP mouse, susceptibility to force loss in low K⁺
differs by sex, "basis unknown"; a gain-of-function Na_v mutation is more severe in male mice. One thesis
reports sex differences in excitability of *healthy* murine muscle.

**The thyrotoxic PP asymmetry is the most interesting unexplained fact in this table.** A female-predominant
disease producing a male-predominant paralysis points hard at androgen modulation of the Na⁺/K⁺ pump or
K⁺ channels.

---

## 4. The cross-cutting pattern (my framing)

1. **Direction flips by organ and by readout.** Women: worse LQTS, more migraine. Men: worse Brugada, worse
   periodic paralysis, more Dravet seizures in adult mice. There is no single "women have more excitable
   membranes" rule — the same hormonal milieu helps in one tissue and harms in another.
2. **Depth of evidence is wildly uneven.** Cardiac has hormone-by-current mechanism tables; neuro has mouse
   data and one hormone hypothesis; muscle has almost nothing in humans.
3. **Everything measures outcome, not readability.** Across all three systems, the literature asks "who gets
   sicker". Nobody asks "whose signal carries more information about which channel is broken".

### The binding constraint: sex-specific model inputs (searched 4 Dec 2026)

The analysis needs a **sex-specific conductance table** as input. Checked which organs have one:

| Organ | Sex-specific model | Source |
|---|---|---|
| **Heart** | Yes, several | Yang & Clancy 2012; Peirlinck 2021; sex-specific electromechanical models, bioRxiv 2025 |
| **Vascular smooth muscle** | **Yes, one** | Hernandez-Hernandez et al., *eLife* 2024 — mesenteric artery, sex-specific K_v2.1 / Ca_v1.2, predicts greater female sensitivity to Ca²⁺-channel blockers |
| **Skeletal muscle** | **None found** | — |
| **Cortex / EEG** | **None found** | Human cortical models use rodent channel distributions from single neurons; one PLOS Biology study found **no** sex association for somatic HCN channels in human neurons |

**Consequence:** EEG and EMG versions of this question are not currently answerable. Building a "female
cortical model" today means inventing the sex differences, so the result would measure the assumption,
not the biology. **The bottleneck is sex-specific expression data, not the method.** Naming that is a
stronger claim than promising three organs.

Framing to use: *the method is organ-agnostic; the data is not.* Heart first because it is the only organ
where the inputs exist. Smooth muscle is the plausible second (and links to the migraine/vascular thread).

### Dropping the sex axis for non-cardiac organs (searched 4 Dec 2026)

The sex axis is specific to my cardiac project. For other organs the general question stands on its own:
**given a validated biophysical model of an excitable tissue and a standard clinical recording, which
channel defects are recoverable, and which are confounded with each other?** Without the sex axis, no
sex-specific table is needed — only a forward model and a surface signal. But the organs are not equally open.

| Thread | Status | Evidence |
|---|---|---|
| **Cardiac + sex** | 4/5 novel — the flagship | see `prior-art-report.md` |
| **Skeletal muscle, no sex** | **Appears open** | Forward models exist (Cannon: two-compartment fibre, sarcolemmal + t-tubular, Na⁺/Cl⁻/Kir/Kdr). Used to show a **0.6 mV** shift in Na_v1.4 activation causes myotonia then depolarised paralysis. **No inverse/identifiability work found**, and nothing on the Cl⁻ side |
| **EEG / cortex** | **Crowded** | Identifiability of neural population models fitted to EEG is an active subfield: structural vs practical identifiability on a 22-param model fitted to 82 individuals' EEG (2019); sensitivity-guided Bayesian estimation for Jansen–Rit; *Epilepsia* 2025 fits NMM to paediatric sleep EEG and varies "ion channel conductance" parameters |
| **Cardiac, no sex** | Already done | Jæger, Wall & Tveito 2019 |

**Caveat / possible opening on EEG:** in most neural mass models the "conductances" are *network
connectivity* terms, not biophysical channel conductances. Channel-level identifiability from EEG may still
be unasked — but claiming that fine distinction means entering a crowded field, so it needs a lot of reading
first.

**Why muscle is the best second thread:**
1. Forward models are validated; only the inverse direction is missing.
2. The clinical signal already exists and is standardised — short/long exercise EMG testing, whose
   recognised patterns clinicians already use to point toward Na⁺ vs Cl⁻ vs Ca²⁺ channel disease.
   **So clinicians already do this inference informally; nobody has formalised what is recoverable.**
3. EMG sits closer to the fibre than an ECG does to a myocyte — less blurring to invert.

**To verify before relying on the muscle gap:** search `"periodic paralysis" OR myotonia "parameter
estimation" muscle fiber model` and `EMG "inverse" "ion channel" muscle simulation` on Google Scholar.

### Candidate extensions of my question (unranked, to refine)

- **Cardiac (current project):** per-sex identifiability of conductances from ECG.
- **Neuro:** does EEG carry sex-differing information about excitability parameters? Cortical models with
  per-sex parameters are far less developed than cardiac ones — a bigger gap, and a bigger lift.
- **Muscle:** EMG/compound muscle action potential during exercise tests is already a diagnostic signal with
  a standardised protocol (Fournier patterns). Possibly the *easiest* place to test the identifiability
  idea on real clinical recordings, because the signal is closer to the cell than an ECG is.
- **Cross-system:** SCN1A causes both Dravet and FHM3; Na_v1.4 and Na_v1.5 are siblings. A single framework
  asking "how identifiable is a sodium-channel defect from the surface signal of its organ, per sex" would
  be unusual and genuinely interdisciplinary.

---

## 5. To verify before citing anything above

All items here came from search summaries, not from reading the papers. Before any of this enters an
abstract or a talk:

1. Read the **AHA/Circulation 2021 review, "Sex-Related Differences in Cardiac Channelopathies"** (the
   anchor reference for section 1) and record its actual numbers and its DOI.
2. Confirm the **puberty QT divergence** in a primary source, not a review's summary.
3. Resolve the **estradiol/I_Kr direction conflict** — find both the direct-block paper and the
   trafficking paper and read what conditions each used.
4. Check the **Dravet human SUDEP sex claim** in a primary clinical series, not a preprint's citation.
5. Find the **thyrotoxic PP male predominance** figure in a real cohort.
6. For each table row, note sample size and whether it is human, rabbit or mouse.
