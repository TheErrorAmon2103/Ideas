# From this repo to a paper

*Written 14 December 2026, the day the Connaissance abstract was submitted.*

This is a plan, not a promise. It says what a reviewer will find, what closes each gap, what
each thing actually costs in hours of compute and days of work, and in what order. Costs are
measured on this machine (4 CPU cores, PoCL on CPU), not estimated.

---

## 1. What is already publishable

A self-contained computational result, with controls:

* Thirteen ventricular conductances, all locally identifiable from three-layer action potentials
  in both sexes, with precision spanning roughly a hundredfold.
* Robust sex differences confined to calcium handling, I_Ks and I_Kb — and **not** present in the
  fast membrane currents, I_Kr included. Eight of thirteen hold their direction across
  perturbation sizes; five flip and are reported as unresolvable.
* I_Ks and late I_Na are the most confounded pair (gamma 7.49 men, 9.33 women), which is LQT1
  against LQT3 — the two subtypes managed most differently, and the genotype ECG morphology has
  identified worst since Zhang 2000.
* Two manoeuvres that break the confound, each against a sample-count control that moved gamma
  not at all: a modelled mexiletine challenge (to 3.05 and 2.42) and multi-rate observation
  (to 5.09 and 3.84).
* Three numerical audits — finite-difference step size, grid spacing, alternans phase — one of
  which withdrew a result that had already been written into an abstract.

That last point is worth keeping. A paper that shows its own withdrawn result, with the test that
caught it, is more credible than one that shows only what survived.

## 2. The three holes a reviewer will find

### Hole 1 — one model, one table. *The largest.*

Everything rests on O'Hara-Rudy 2011 plus Peirlinck 2021 Table 1. The obvious question is whether
"identifiability is sex-dependent" is a property of the heart or a property of that table.
`step-robustness.md` already rules out the baseline-scaling explanation — but ruling out one
explanation is not the same as showing the result transfers.

**Revised 14 Dec 2026, and the revision makes this hole deeper, not shallower.** This section used
to say the repo "already knows the tables disagree (Yang & Clancy 2012 and Doherty 2025 differ from
Peirlinck)". Having read Yang & Clancy's supplement, that was wrong about Yang & Clancy: six of
Peirlinck's twelve rows are Yang & Clancy's numbers times one constant per row, and Peirlinck's
whole mid column is the endocardial ratio times O'Hara-Rudy's own mid factor — Gaborit 2010
sampled epicardium and endocardium only (PMID 20600101). Full working in `docs/sex-tables.md`.

Two consequences. First, the Yang & Clancy variant below is a much weaker test than it looked: it
changes two rows (I_to, I_NaK), removes sex scaling from four more, and cannot be run on three
layers at all. It is still worth having and it is cheap, but it does not answer the reviewer's
question. Second, there is now only **one** sex table in the literature for this model, not three,
so "is this a property of the table" needs a different answer — ToR-ORd, or Doherty 2025
(endocardium only), or a sensitivity analysis over the table's own reported standard deviations,
which Yang & Clancy print and nobody has propagated.

**What closes it, cheapest first:**

| Work | Cost | What it buys |
|---|---|---|
| ~~Re-run the cell-level analysis with the Yang & Clancy 2012 scaling~~ **done, 14 Dec 2026** | half a day, 8 min compute | Two-layer only. Answers less than hoped — see above and `docs/sex-tables.md`. |
| Propagate Yang & Clancy's published SDs (they give ± on every ratio) through the analysis | ~2 days, a few hours compute | The strongest cheap answer left: shows whether the sex differences survive the uncertainty in the table they come from. Nobody has done this. |
| Re-run with ToR-ORd (Tomek 2019/2020) | about a week — new CellML, re-map `TARGETS`, re-verify the dt guard | Different model, modern and better validated at the plateau. This is the one a reviewer actually wants. |
| Both, as a 2x2 | add ~2 days | Separates "model effect" from "table effect". |

Yang & Clancy is done. The uncertainty propagation is now the cheapest work that genuinely
addresses the hole, and ToR-ORd is still the one a reviewer actually wants.

### Hole 2 — local, not global

Cramér-Rao bounds at one operating point, 10% perturbations, unbiased estimators. All three are
stated honestly throughout, but a reviewer will still ask for something global.

| Work | Cost | What it buys |
|---|---|---|
| Profile likelihood for I_Ks and late I_Na | ~2 days, a few hours compute | Shows whether the confound is a local linearisation or a genuine valley. Cheapest real answer. |
| GP emulator per sex on a few hundred runs, then posterior widths across the parameter range | 1-2 weeks | The global identifiability already planned in the README. Also makes everything downstream cheap. |

The emulator is the better investment if the project continues, because every later analysis needs
thousands of forward runs.

### Hole 3 — the observation model is not an ECG

The feature vector is a 900-sample three-cell AP, not an ECG. The 1D strand's T wave is now known
to be numerically converged and *physiologically* inadequate — tiny and negative, because a
transmural strand has no apex-base or chamber heterogeneity.

Two honest routes, and they lead to different papers:

* **Reframe at AP level.** Present the result as a bound on recovery from the action potential,
  state the ECG as a lossy projection and therefore a *looser* bound, and make no ECG claim the
  observation model cannot carry. Costs nothing but words, and the current abstract already does
  this with "under stated assumptions".
* **Build a real forward model.** Apex-base heterogeneity on a ventricular mesh with lead fields
  (reaction-Eikonal is the cheap option). Weeks of work, and it is the step that would let the
  title say "ECG" without hedging.

Take the first route for a first paper. The second is the natural second paper.

### Also open, and smaller

* **Why faster pacing helps women and not men is unexplained.** The I_Ks-deactivation hypothesis
  was tested and refuted. Nothing has replaced it. A reviewer may not ask, but it is a loose
  thread and it is honest to say so.
* **No validation against real recordings.** Pure in silico. Acceptable for a short conference
  paper, not for a journal paper making clinical claims. The pre-registered FDA ECGRDVQ test
  (inferred G_Kr should track dofetilide concentration, placebo flat) is the plan of record.

## 3. Verification debts

These are owed before the relevant sentence appears in any manuscript.

| Debt | Status | Risk if left |
|---|---|---|
| Zhang et al. 2000 full text | Figures verified from the NLM record for PMID 11104743; full text paywalled and unread | The 47%/63% numbers are safe. The "worst genotype" framing rests on the abstract — check the Discussion before leaning on it harder. |
| Peirlinck 2021, read in full | Outstanding; `reading-queue.md` calls it the only remaining **correctness** check | Highest-risk item in the repo. Everything downstream uses that table. |
| bioRxiv 2022.05.16.492203 author list | Fetch returned 403; not confirmed as the Whittaker paper | Affects the novelty sentence in the Background. Get it through a library or ask a librarian. |

## 4. What a manuscript needs that does not exist yet

* **Figures.** Two exist and are reusable (`cell_identifiability.png`, `gamma_vs_rate.png`). A
  paper wants about four: a model-and-sex-table schematic with the APs; the per-channel
  Cramér-Rao bounds by sex; a collinearity matrix; and the separability result.
* **A full results table** — all thirteen conductances, both sexes, CR-SD, sensitivity norm, and a
  robustness flag from `step-robustness.md`. The data is in `results/cell_identifiability.json`;
  nobody has written the table.
* **Methods prose.** `methods-to-state.md` already lists every observation choice that is part of
  the result. It needs turning into paragraphs, not re-deriving.
* **Code and data availability.** Zenodo deposit — account exists, confirmation pending. A DOI
  belongs in the manuscript.
* **A supervisor.** This has been one person's project with AI assistance. A journal will expect a
  named senior author who can vouch for the physiology. Dr. Rekha has already reviewed the
  abstract and caught a real overclaim, which is the relevant qualification.
* **Ethics.** None required — entirely in silico, no human or animal data. Say so explicitly;
  reviewers look for the statement, not the approval.

## 5. Where to send it

| Venue | Fit | What it needs first |
|---|---|---|
| **Computing in Cardiology** | Best first target. Four pages, in-silico identifiability work is routine there, and it is citable and indexed. | Hole 1 (Yang & Clancy variant) and the AP-level reframe. Nothing else. |
| **Frontiers in Physiology**, Cardiac Electrophysiology | Natural home — Peirlinck 2021 and Yang & Clancy 2012 both appeared there. Full-length. | Holes 1 and 2, and the full results table. |
| **PLOS Computational Biology** | Higher bar. | All three holes, including a real forward model. |
| **Journal of Electrocardiology** / **Europace** | Only with real-data validation. | ECGRDVQ. |

Check the current call for dates rather than trusting any written here.

## 6. Order of work

Constraints: exams 17, 21, 23 and 26 December; Connaissance presentation 12–14 February.

**Now until 27 December — nothing.** Exams. The abstract is submitted; the repo is consistent.

**Late December, one day.** Read Peirlinck 2021 in full against `chanmap/tables.py`. It is the
only outstanding item that can make the existing work *wrong* rather than merely incomplete, and
it is cheap. Do it before any new analysis.

**Late December, same sitting.** Decide the I_CaL question that the Yang & Clancy reading opened
(`docs/sex-tables.md` sec. 4 and 5). O'Hara-Rudy gives `ICaL.PCa` a celltype factor of 1.2 in epi
and 2.5 in mid; Peirlinck's table has no I_CaL row, so this repo currently discards both. The
measured cost is **+20.85 ms of mid-cell APD90 in men and +19.60 ms in women**, and a mid-cell
calcium transient about a third of what ORd should give. Nothing else in the repo is worth
re-running until this is settled, because it moves every number.

**January, in this order.**
1. ~~Yang & Clancy table variant~~ — done 14 December. See `docs/sex-tables.md`.
2. The full thirteen-row results table and the two missing figures. The data already exists.
3. Profile likelihood for the confounded pair. Two days. Closes the cheap half of hole 2.
4. Draft the four-page paper against the Computing in Cardiology format.

**February, before the 14th.** Presentation. Have ready: why 150 bpm is not a manoeuvre you would
perform on a long-QT patient; why the bound is protocol-dependent rather than fundamental; and
what the phase test caught, which is the best evidence that the numbers in the abstract were
checked rather than assumed.

**After February.** ToR-ORd, then the emulator, then ECGRDVQ. That sequence is one paper's worth
of work and turns the conference paper into a journal paper.

## 7. The single most useful thing

If only one item gets done: **read Peirlinck 2021 in full.** Everything in this repo is downstream
of that table, one error in it has already been found and corrected (the I_pCa / I_CaL mix-up on
5 December, which changed four findings), and it is a day's reading rather than a week's compute.

The 14 December Yang & Clancy reading sharpened what to look for. Two specific questions now have
answers waiting in that paper, and both change numbers rather than wording:

1. Does their model apply O'Hara-Rudy's own celltype factor to I_CaL? Their Table 1 lists only the
   currents they scale by gene expression, which does not settle it. Look in their methods for how
   the epi/mid/endo cells are instantiated — whether `celltype` is set per layer, or whether every
   cell is the endocardial baseline with Table 1 applied on top.
2. Where does the I_pCa midmyocardial value of 1.97 / 3.17 come from? It is the endocardial ratio
   times 2.5, and 2.5 is I_CaL's mid factor and no other current's. If their text does not account
   for it, that is a second error in the published table, found the same way as the first.

Their APD table is the quickest check on question 1. If their male endo/epi APDs reproduce under a
per-layer `celltype`, the switch was live and this repo should restore it.
