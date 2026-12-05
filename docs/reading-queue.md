# Reading queue

Updated 5 Dec 2026. Five papers read in full today (Nishikimi, Sui, Lakshmikanthan, Jæger,
Solís-Lemus) — all verdicts in `prior-art-report.md` §"Primary-source verification".

## Before the 14 December abstract

### 1. Peirlinck, Sahli Costabal & Kuhl 2021 — *not* a novelty check, a correctness check
*Front Physiol* 12:708435 · **open access** · doi:10.3389/fphys.2021.708435

The only remaining item that can make the work **wrong** rather than merely incomplete. Every
number in this project descends from their sex × layer conductance table, transcribed into
`chanmap/tables.py`. A transcription error would not look like an error — it would look like a
result, and the sex difference could be an artefact of a typo.

**What to do:** open their Table 1 next to `chanmap/tables.py` and check every value, both sexes,
all three layers. Twenty minutes. Do this first.

Note their table is itself derived (Gaborit 2010, 20 human hearts, via Yang & Clancy 2012), so also
check that what the repo calls a Peirlinck factor is what Peirlinck call it — a units or
normalisation mismatch is the likelier error than a mistyped digit.

### 2. Zhu, Nebot, Plappert, Gillette & Oomen 2026 — the most dangerous paper left
*Am J Physiol Heart Circ Physiol*, "Inclusive computational models of the heart: sex as a
biological variable" · doi:10.1152/ajpheart.00502.2026 · epub 18 Sep 2026
*Volume and pages recorded as 331, H2214–H2244 — **unverified**, confirm before citing.*

A **review whose stated purpose is to map the gaps in sex-inclusive cardiac modelling.** That makes
it the single source most likely either to confirm the A1/A2 gap or to name whoever has filled it.
Two outcomes, both worth knowing before standing at a podium:
- It names the identifiability gap → cite it, and the gap is asserted by a review rather than by us.
- It names someone who has closed it → find out now, not during questions.

**Access:** `journals.physiology.org` returned HTTP 403 in three sessions, so it cannot be fetched
here. Try the college library (institutional AJP access), then PubMed/PMC for an author manuscript,
then emailing the corresponding author — reviews are usually shared on request.

**What to look for:** any sentence about identifiability, parameter recoverability, inverse problems
or calibration in sex-specific models; and the reference list, which is a ready-made map of who
works on this.

## Useful, not blocking

### 3. Qian et al. 2025 — *Nat Cardiovasc Res*
Found a sex difference in an **inferred** potassium conductance without splitting the estimator by
sex. A "partially done" risk to A1/A2, not a kill: the distinction is that an estimator applied to
both sexes is not an estimator whose *precision* was measured in each. **Look for:** whether any
per-sex parameter-recoverability or uncertainty analysis appears anywhere.

### 4. Malik et al. 2026 — *PLoS Comput Biol*
Open access, so easy to get. Same question as Qian: any per-sex parameter recoverability.

## Not needed

### García-Isla 2022 PhD thesis — Politecnico di Milano
[PDF](https://www.politesi.polimi.it/retrieve/99e58987-f14a-4a4b-ae60-bafbfa6a6b9c/PhD_Thesis_GGI_r_final.pdf)
Relevant only to **project 05** (Poincaré-image beat classification), which is archived on the
`archive/all-ideas` branch. Skip unless project 05 is revived.

## January, for the second sex-table robustness test (not novelty checks)

- **Yang & Clancy 2012**, *Front Physiol* — the source Peirlinck's table passes through.
- **Doherty et al. 2025**, *AJP-Heart* — an independent sex-scaling table. Re-running the
  identifiability analysis under a second table tests whether the sex difference is a property of
  the physiology or of one table's particular numbers. This is the strongest robustness check
  available and it needs no new machinery.
