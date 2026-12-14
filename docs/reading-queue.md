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

**Updated 14 Dec 2026.** Yang & Clancy 2012 has now been read in full, supplement included, and it
narrows this task to two specific questions — both of which change numbers rather than wording.
Working in [`sex-tables.md`](sex-tables.md); the short version is that Peirlinck's table *is* Yang
& Clancy's, rescaled, with a mid column that no measurement supports.

1. **Does their model apply O'Hara-Rudy's own celltype factor to I_CaL?** Their Table 1 has no
   I_CaL row, and this repo therefore runs epi and mid cells with *endocardial* I_CaL — worth
   20.85 ms of mid-cell APD90 in men and 19.60 ms in women, and about two-thirds of the mid cell's
   calcium transient. Look for how the three cells are instantiated: `celltype` set per layer, or
   one endocardial baseline with Table 1 on top. Their published APD table is the quickest check.
2. **Where does the I_pCa mid value of 1.97 / 3.17 come from?** It is the endocardial ratio times
   2.5, and 2.5 is I_CaL's mid factor and no other current's. I_pCa has no celltype dependence in
   ORd at all. If their text does not account for this, it is a second error in the published
   table, found the same way as the first.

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

## The methodological lineage — thin, and the cheapest gap to close

Everything above is *novelty* searching: has anyone done my specific thing. A paper also needs the
methodological ancestry of the question, and that is currently close to absent. A methods-oriented
reviewer will notice. These are framing reads, not deep ones, and all are open access.

- **Gutenkunst et al. 2007**, "Universally sloppy parameter sensitivities in systems biology
  models", *PLoS Comput Biol* 3(10):e189. **The foundational paper.** Systems-biology models
  generically have sensitivity eigenvalue spectra spanning many decades, so most parameter
  *combinations* are unrecoverable even while model *predictions* stay well constrained. Jæger's
  condition number of order 10⁶ **is** sloppiness in this sense, and so is the condition number
  this project reports. Not citing it reads as not knowing it exists.
- **Raue et al. 2009**, *Bioinformatics* 25(15):1923–1929 — profile likelihood for practical
  identifiability. The standard reference, and the method Lakshmikanthan 2026 used.
- **Chis, Banga & Balsa-Canto 2011**, *PLoS ONE* 6(11):e27755 — structural vs practical
  identifiability. The distinction this project's claims rest on, so it should be cited where the
  claim is stated.

## Search coverage: what has never been looked at

Stated plainly because a documented absence is a citable methods sentence and an undocumented one
is a guess.

- **Google Scholar: never searched.** Blocked in every session. The largest hole — Scholar indexes
  theses, conference abstracts and non-indexed preprints, and its "cited by" beats every API used.
- **CinC 2024–2026: effectively uncovered**, and Computing in Cardiology is *the* venue for this
  work. Needs a hand-scan of the proceedings indexes.
- **Conference abstracts generally: the likeliest hiding place for a scoop.** Identifiability
  analyses often appear as a CinC/EMBC/Heart Rhythm abstract a year or two before the paper, and
  are badly indexed everywhere. Not fixable with better queries.
- **arXiv: not covered at all** — Europe PMC does not index it. A specific hole under A2 (ML inverse
  inference), less so A1.
- **Systematic bias:** every query string here was chosen by one searcher (AI-assisted), so framings
  nobody thought of were never searched. The five full-text reads partly compensate — Solís-Lemus
  surfaced from Lakshmikanthan's discussion, not from a query — but the real fix is **a domain
  expert reading `prior-art-report.md` and being asked what is missing.**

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

## An asset worth knowing about: Nishikimi's dataset is public

Nishikimi et al. 2026 declare "The author(s) received no specific funding for this work", but their
data availability statement points at **ut-heart.com/ECGdata_fugaku/database_download.html** — the
30,720 synthetic 12-lead ECGs were generated with UT-Heart (a multiscale finite-element whole-heart
simulator developed over ~two decades) on **Fugaku**, a national supercomputer. "No specific
funding" means no earmarked grant for the analysis, not no resources: they inherited a very large
pre-existing asset.

**And it is downloadable.** That matters here, because ECG-level identifiability (claim A1b) is
currently blocked — the 1D transmural strand produces almost no T wave under male Peirlinck
scaling, so its pseudo-ECG cannot carry the analysis. These are real simulated 12-lead ECGs from a
full 3D heart with ground-truth parameters attached.

- **Serves A1b** (ECG-level conductance identifiability, sex-agnostic, independently scored 4/5).
- **Does not serve A1**: the dataset has no sex variable at all — anatomy enters only as a single
  LV sphericity index. Verified by full-text search.
- **Framing writes itself:** using their own published dataset to answer the identifiability
  question their authors list as a limitation.
- Check the licence and terms before use, and verify the parameter definitions in their Table 1
  against what the download actually contains. Their design is binary — every continuous parameter
  takes exactly two values — so the sampling may be unsuitable for a sensitivity matrix without
  regenerating or interpolating. **Check this before planning any work on it.**

January at the earliest.

## January, for the second sex-table robustness test (not novelty checks)

- **Yang & Clancy 2012**, *Front Physiol* — the source Peirlinck's table passes through.
- **Doherty et al. 2025**, *AJP-Heart* — an independent sex-scaling table. Re-running the
  identifiability analysis under a second table tests whether the sex difference is a property of
  the physiology or of one table's particular numbers. This is the strongest robustness check
  available and it needs no new machinery.
