# Prior art: Poincaré-plot (Lorenz / RR return map) images as CNN input, and per-beat Poincaré-image + 1D-waveform fusion for inter-patient AAMI beat classification

Claim being checked: "For every heartbeat, rasterise a local Poincaré plot image from the preceding ~32 RR intervals plus the following one. Use 2 channels (context cloud + the beat's own point) and normalise the axes by the record's median RR. Encode the image with a small 2D CNN plus SD1/SD2 descriptors. Fuse it with a 1D ResNet on the beat waveform (late fusion with RR features) for AAMI N/S/V/F beat classification under the de Chazal inter-patient MIT-BIH split (DS1 train / DS2 test)." Student results over 3 seeds: fusion macro-F1 0.489 ± 0.032, ResNet alone 0.476 ± 0.033, Poincaré-only 0.419.

**Search log (for reproducibility)**
- Europe PMC REST API (worked). Full-text queries: `"Poincare plot" AND (CNN OR "convolutional neural network") AND (ECG OR arrhythmia OR "atrial fibrillation")` (112 hits, mostly noise); `"Lorenz plot" AND ("convolutional neural network" OR "deep learning")` (20 hits); `"Poincare" AND "inter-patient" AND MIT-BIH` (7 hits, none relevant to beat classification); `("RR scatter" OR "scatter plot" OR "Poincare image") AND "deep learning" AND heartbeat classification` (97 hits, noise). Title/abstract query: `(poincare OR "lorenz plot" OR "scatter plot" OR scattergram) AND ("heartbeat classification" OR "beat classification" OR MIT-BIH) AND (convolutional OR "deep learning")` returned **1 hit**, the Yao 2024 AF paper.
- Semantic Scholar Graph API: **unreachable in practice** (HTTP 429 rate limit on all 6 queries: "Poincare plot image convolutional neural network ECG", "Lorenz plot convolutional neural network atrial fibrillation", "Poincare plot deep learning heartbeat classification", "RR interval scatter plot image deep learning arrhythmia", "inter-patient heartbeat classification RR interval CNN fusion", "Poincare plot ResNet ECG").
- Crossref REST API (worked): used to verify bibliographic data and DOIs.
- General web search (worked): about 9 queries, including "Poincaré plot image convolutional neural network atrial fibrillation", "Lorenz scatter plot deep learning arrhythmia Holter premature beats", "heartbeat classification Poincaré plot image CNN fusion waveform MIT-BIH inter-patient", "multimodal ... waveform and Poincaré plot image fusion two-branch", "inter-patient MIT-BIH DS1 DS2 macro F1", and the authors' names García-Isla / Corino / Mainardi.
- IEEE Xplore document pages: fetching returned empty (JavaScript-rendered), so IEEE metadata was taken from Crossref. Google Scholar was not queried directly because it normally blocks automated access, so it is unverified. arXiv PDFs and PMC/Frontiers HTML pages fetched normally.

---

## Q1. Which papers use Poincaré/Lorenz plot images as CNN (or other deep image model) input for ECG arrhythmia analysis?

### Takeaway
Poincaré/Lorenz-plot images fed to CNNs or ViTs form an established line of work. Almost all of it does AF or rhythm detection on multi-beat segments or whole Holter recordings. The closest work is García-Isla, Mainardi & Corino (CinC 2021), from Politecnico di Milano. They feed RR and dRR "Poincaré Images" to a 2D CNN under patient-wise CV to flag 30-beat segments that contain atrial or ventricular ectopic beats. That is ectopy detection, but at segment level, not per beat, and not fused with the waveform.

### Cited Findings
**Closest work: ectopic-beat detection from Poincaré images (Politecnico di Milano group)**
- García-Isla G, Mainardi L, Corino VDA. "A Poincaré Image-Based Detector of ECG Segments Containing Atrial and Ventricular Beats." Computing in Cardiology 2021, Vol 48. DOI 10.22489/CinC.2021.249 (IEEE Xplore 9662934). — [PDF](https://re.public.polimi.it/retrieve/e0c31c12-af02-4599-e053-1705fe0aef77/Lupe_CinC_2021.pdf); [CinC page](https://www.cinc.org/2021/Program/accepted/249.html); [IEEE](https://ieeexplore.ieee.org/document/9662934/)
  - The ECG is split into **30-beat segments with 50% overlap**. Each segment becomes a binarised Poincaré Image of RR (range [0,1600] ms) and/or dRR ([-800,800] ms), with **40 ms bins**, i.e. absolute ms axes and no per-record normalisation. — [PDF](https://re.public.polimi.it/retrieve/e0c31c12-af02-4599-e053-1705fe0aef77/Lupe_CinC_2021.pdf)
  - **Labels are per segment.** A segment is "A/V" if it contains at least one atrial or ventricular beat, otherwise "N". There is no per-beat label, no AAMI N/S/V/F classes and no separation of S from V. — same source
  - Model: 2D CNN ("25 layers", 3×3 kernels, max-pool, FC-100, sigmoid). Inputs tested: RR, dRR, or RR+dRR images, with no significant difference between them. There is **no waveform branch**. — same source
  - Data: SVDB (78 records) and LTSTDB (80 patients), **not MIT-BIH**. Evaluation: patient-wise 10-fold CV. Patient-wise median accuracy 97.90%, Se 96.03%, PPV 91.91% (RR input). — same source
  - The authors explicitly suggest the segment detector could later be "coupled with an already existing automatic beat classifier" as future work. The pairing of a Poincaré-image branch with a beat classifier is therefore flagged as an idea in their paper, though not implemented as fusion. — same source
- García-Isla G, Corino VDA, Mainardi LT. "Poincaré Plot Image and Rhythm-Specific Atlas for Atrial Bigeminy and Atrial Fibrillation Detection." IEEE JBHI 25(4):1093–1100, 2021. DOI 10.1109/JBHI.2020.3012339. This is the origin of the "Poincaré Image" representation. It builds rhythm-specific reference "atlases" from Poincaré Images of 80% of patients and uses RR intervals only. The search snippet does not mention a CNN. — [DOI](https://doi.org/10.1109/jbhi.2020.3012339); Crossref metadata
- García-Isla G, Mainardi L, Corino VDA. "A Detector for Premature Atrial and Ventricular Complexes." Front. Physiol. 12, 2021. DOI 10.3389/fphys.2021.678558. This one is **per-beat**, but uses a random forest on 185 handcrafted features (41 HRV and 144 morphological), with **no Poincaré images and no CNN**. Evaluation is patient-wise 10-fold on LTSTDB+SVDB, not MIT-BIH. Median PAC PPV was 35.68% and PVC PPV 79.63%. — [Frontiers](https://www.frontiersin.org/articles/10.3389/fphys.2021.678558/full)
- García-Isla's PhD thesis (Politecnico di Milano, 2022, supervised by Corino and Mainardi) covers transforming RR intervals into Poincaré Images and feeding them to a CNN. Full contents not verified. — [PhD thesis PDF](https://www.politesi.polimi.it/retrieve/99e58987-f14a-4a4b-ae60-bafbfa6a6b9c/PhD_Thesis_GGI_r_final.pdf)

**AF detection from Poincaré/Lorenz images with CNNs**
- Hayano J, Kisohara M, Masuda Y, Yuda E. "Detection of paroxysmal atrial fibrillation by Lorenz plot imaging of ECG R-R intervals." Proc. SPIE (International Forum on Medical Imaging in Asia 2019). DOI 10.1117/12.2523310. Lorenz-plot images were built from **600-RR segments** and a CNN was trained on about 10k AF and 10k non-AF images. It reported 100% Se/Sp on 50 independent 24 h recordings. — [ADS abstract](https://ui.adsabs.harvard.edu/abs/2019SPIE11050E..1OH/abstract)
- Kisohara M, Masuda Y, Yuda E, Ueda N, Hayano J. "Optimal length of R-R interval segment window for Lorenz plot detection of paroxysmal atrial fibrillation by machine learning." Biomed Eng Online 19:49, 2020. DOI 10.1186/s12938-020-00795-y. It studied CNN performance against window length on 32×32 Lorenz-plot images (ALLSTAR Holter data). Yao 2024 quotes its conclusion that the optimal window for 32×32 images is **85 beats**. — [PMC7298777](https://pmc.ncbi.nlm.nih.gov/articles/PMC7298777/); [Yao 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11265054)
- Yao Y, Jia Y, Wu M, et al. "Detection of atrial fibrillation using a nonlinear Lorenz Scattergram and deep learning in primary care." BMC Prim Care 25:267, 2024. DOI 10.1186/s12875-024-02407-3. Lorenz scattergrams of **85 R waves, step 9 beats, 32×32 px**, fed to a 3-conv-layer CNN. Training data came from MIT-BIH NSR, MIT-BIH Arrhythmia and LTAFDB with a **random 9:1 split (not patient-wise)**. External validation: 113 patients, LS-level accuracy 0.967. — [PMC11265054](https://pmc.ncbi.nlm.nih.gov/articles/PMC11265054)
- Jeong, Miranda, Itiki. "On the use of a residual convolutional neural networks and images derived from Poincaré-plots for the detection of atrial fibrillation." 2021 IEEE CHILECON. DOI 10.1109/CHILECON54041.2021.9703049. Poincaré plots of **10 consecutive RR intervals**, with points joined to the origin, fed to a residual CNN for NSR vs AF. The procedure was repeated with 60 RR. Reported accuracy was up to 99.14%, but one review attributes that figure to another study, so verify before citing. — [IEEE](https://ieeexplore.ieee.org/document/9703049); Crossref
- Applied Sciences 2022, 12(5):2387. "A Heart Rate Variability-Based Paroxysmal Atrial Fibrillation Prediction System." DOI 10.3390/app12052387. It converts HRV sequences into **four image matrices via extended Poincaré plots**, then uses a CNN. — [DOI](https://doi.org/10.3390/app12052387)
- US Patent 11,596,344, "Deep neural network on ECG Poincare plot for atrial fibrillation classification" (title only seen). — [USPTO PDF](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11596344)
- Lown M, et al. PLoS ONE 15(1):e0227401, 2020. A decorrelated Lorenz plot of 60 RR intervals, wavelet-compressed to an **8×8 image**, fed to an **SVM, not a CNN**. — [PLoS ONE](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0227401)

**Multi-class rhythm classification of Holter Lorenz/scatter-plot images**
- Wu Y, Xu X, Gong X, Cheng Q, Yao C, He F, Cheng J. "Abnormal classification of electrocardiogram scatter plot based on token selection vision transformer." Digital Health 11:20552076251395553, 2025. DOI 10.1177/20552076251395553. It classifies **whole Lorenz-RR scatter-plot images** (224×224) from dynamic ECG into sinus rhythm, VPB, SVPB, AF, AF+VPB and flutter (9,000 images, single hospital). TSViT reached 97.09% accuracy. The split is not stated as patient-wise, there is no per-beat classification and no waveform fusion. — [PMC12603004](https://pmc.ncbi.nlm.nih.gov/articles/PMC12603004/)
- Bao, Cao, Yan, Shen. "Heart Rhythm Anomaly Recognition Based on ECG Lorenz Plot." 2022 4th ICNLP, pp. 299–303. DOI 10.1109/ICNLP55136.2022.00054. Method not verified. — Crossref; cited in [Wu 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12603004/)
- "Multi-label arrhythmia classification from Holter scatter plots using deep learning and clinically oriented thresholds." Research Square preprint rs-9724719 (single-centre). It reports the strongest discrimination for AF, flutter, PAC and PVC. Details could not be fetched. — [Research Square](https://www.researchsquare.com/article/rs-9724719/v1)
- Clinical basis (no deep learning): Esperer et al., "Cardiac Arrhythmias Imprint Specific Signatures on Lorenz Plots." Ann Noninvasive Electrocardiol 2008. On 24 h Holter, characteristic Lorenz-plot shapes mark AF (fan), atrial premature beats and frequent VPBs. — [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1542-474X.2007.00200.x)

### Inferences
- Every Poincaré/Lorenz-image CNN found works on a multi-beat window (10 to 600 RR, or a whole Holter record), and each image gets a single label (AF / non-AF, rhythm class, or "segment contains ectopy"). None of them produces a label for each individual beat in AAMI classes.
- Most use absolute-ms axes. I found no paper that normalises the Poincaré-image axes by the record's median RR.
- I found no paper that uses a second channel marking "the current beat's own point". That two-channel design, which turns a segment-level image into a beat-centred query, appears to be the student's specific twist.

### Gaps
- The full text of García-Isla's PhD thesis was not read. It may contain a per-beat or MIT-BIH extension of the Poincaré-image CNN. **This is the single most important item to check by hand.**
- Methods of Bao 2022 (ICNLP) and the Research Square Holter preprint are unverified.
- Google Scholar, IEEE Xplore full-text search and the CNKI Chinese literature ("Lorenz-RR散点图 深度学习") were not searched. Chinese Holter-industry work on Lorenz scatter plots exists, mostly whole-record and in Chinese journals, and could not be checked.

---

## Q2. Is there prior work fusing RR/rhythm images (Poincaré or otherwise) with waveform CNNs for beat classification, especially inter-patient MIT-BIH?

### Takeaway
Fusing a 2D image of the ECG with a 1D signal branch is common, but the images are transforms of the **waveform** (Gramian angular fields, recurrence plots, Markov transition fields, spectrograms), not RR Poincaré plots. Many inter-patient papers combine RR-interval **features** with morphology. I found **no** paper that fuses a Poincaré/RR-scatter **image** branch with a waveform CNN for per-beat AAMI classification, inter-patient or otherwise.

### Cited Findings
- Ahmad Z, Tabassum A, Guan L, Khan NM. "ECG Heartbeat Classification Using Multimodal Fusion." IEEE Access 9:100615–100626, 2021. DOI 10.1109/ACCESS.2021.3097614. It fuses GAF, recurrence-plot and MTF images of the beat waveform, either as one image (MIF) or at feature level (MFF). These are images of the waveform, not of RR dynamics. — [arXiv 2107.09869](https://arxiv.org/html/2107.09869v1)
- GAF-FusionNet (2025, arXiv 2501.01960): a 1D CNN+BiLSTM on the waveform plus a 2D CNN on a Gramian Angular Field image, fused by split attention. Again a waveform image. — [Pith summary](https://pith.science/paper/2501.01960)
- "An analytics framework for multimodal fusion of cardiac signals and recurrence images in arrhythmia classification" (ScienceDirect, 2026): a GRU on the 1D ECG plus a CNN on its recurrence-plot image, fused by a transformer. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2772442526000444)
- "Multimodal ECG heartbeat classification method based on a convolutional neural network embedded with FCA" (PMC11639721). A multimodal heartbeat CNN; no Poincaré input found in the search summary. — [PMC11639721](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11639721/)
- "Intra- and Interpatient ECG Heartbeat Classification Based on Multimodal Convolutional Neural Networks with an Adaptive Attention Mechanism." Applied Sciences 14:9307, 2024. DOI 10.3390/app14209307. Multimodal and inter-patient. Its modalities were not verified, but the search summary gives no sign of Poincaré images. — [DOI](https://doi.org/10.3390/app14209307)
- Inter-patient works combining RR **features** with morphology (no Poincaré image):
  - de Chazal P, O'Dwyer M, Reilly RB. IEEE TBME 51:1196–1206, 2004. DOI 10.1109/TBME.2004.827359. Defines the DS1/DS2 split. — Crossref
  - Mondéjar-Guerra V, et al. BSPC 47:41–48, 2019. DOI 10.1016/j.bspc.2018.08.007. "Fusing temporal and morphological information" via an SVM ensemble. — Crossref
  - Lin & Yang. Math Probl Eng 2014:712474. DOI 10.1155/2014/712474. Uses normalised RR intervals. Normalising RR by a local or record average is long-established, so the student's median-RR normalisation of the axes is a variant of known practice. — Crossref
  - Zhang Z, et al. Comput Biol Med 46:79–89, 2014. DOI 10.1016/j.compbiomed.2013.11.019. — Crossref
  - Garcia G, et al. Sci Rep 7, 2017. DOI 10.1038/s41598-017-09837-3. — Crossref
  - Mathews SM, et al. Comput Biol Med 99:53–62, 2018. DOI 10.1016/j.compbiomed.2018.05.013. — Crossref
  - Niu J, et al. IEEE JBHI 24:1321–1332, 2020. DOI 10.1109/JBHI.2019.2942938. Symbolic representations with a multi-perspective CNN. — Crossref
  - Wang G, et al. Neurocomputing 454:339–349, 2021. DOI 10.1016/j.neucom.2021.04.104. Unsupervised domain adaptation. — Crossref
  - Li, Qian, Li. CMPB 214:106582, 2022. DOI 10.1016/j.cmpb.2021.106582. Improved deep residual CNN, inter-patient. — Crossref
  - Kiranyaz S, Ince T, Gabbouj M. IEEE TBME 63:664–675, 2016. DOI 10.1109/TBME.2015.2468589. Patient-specific 1D CNN, not inter-patient. — Crossref
- SD1/SD2 used as scalar features (not images) is old practice. One example is a CinC 2015 false-alarm-reduction algorithm. — [CinC 2015](https://www.cinc.org/archives/2015/pdf/0745.pdf)
- Europe PMC title/abstract search for Poincaré/Lorenz/scatter plot + beat classification/MIT-BIH + CNN/deep learning returned only one paper, the Yao 2024 AF paper. No per-beat or inter-patient Poincaré-image classifier appeared. — Europe PMC REST query (see search log)

### Inferences
- **Verdict: partially done, but the specific combination appears novel**, with the caveat that Google Scholar, IEEE full text, CNKI and the García-Isla thesis were not fully searched.
  - **Already done:**
    - Poincaré/Lorenz images fed to CNNs (many AF papers since 2019; Wu 2025 for multi-class rhythms).
    - Poincaré-image CNNs for detecting atrial/ventricular ectopy under patient-wise evaluation (García-Isla 2021, segment level, binary N vs A/V).
    - SD1/SD2 descriptors.
    - RR normalisation.
    - Late fusion of RR features with waveform CNNs under the de Chazal split.
    - Multimodal image+waveform fusion for beats, using waveform-derived images.
  - **Not found anywhere:**
    - A beat-centred, sliding-window ("local") Poincaré image that yields one image per beat.
    - The two-channel encoding (context cloud + current-beat point).
    - Median-RR-normalised image axes.
    - Fusing such an image with a 1D ResNet waveform branch.
    - Evaluating it on AAMI N/S/V/F under DS1/DS2.
- A fair novelty claim is incremental: "first per-beat local Poincaré image representation for AAMI inter-patient beat classification and its fusion with a waveform CNN". It should cite García-Isla 2021 (CinC) as the closest precedent and say explicitly that their method is segment-level, binary and RR-only.
- Reviewers will likely argue that the 2D image is mostly a learned re-encoding of the RR intervals already given to the fusion head as features. The student's small gain (0.489 vs 0.476, with SD about 0.03 over 3 seeds) does not separate the two. An ablation is needed: ResNet + the same 33 raw RR values (or an MLP/1D-CNN on them) vs ResNet + Poincaré image.

### Gaps
- No exhaustive check of 2023–2026 conference proceedings (EMBC, CinC 2022–2025, ICASSP) for "Poincaré" + "heartbeat classification". CinC 2024 has Politecnico di Milano work (e.g. [CinC2024-088](https://re.public.polimi.it/bitstream/11311/1287493/1/CinC2024-088-Pedro.pdf)) that was not inspected.
- The modalities in Applied Sciences 14:9307 and PMC11639721 were not verified in full text.

---

## Q3. Is a per-beat local (sliding-window) Poincaré image specifically novel vs whole-record or segment Poincaré images?

### Takeaway
Yes, as far as these searches reach. All Poincaré-image deep-learning works found use fixed segments or whole recordings with one label per image. None builds a beat-anchored image with a marker channel for the current beat.

### Cited Findings
- Window sizes in prior work:
  - 10 or 60 RR — Jeong 2021 ([IEEE](https://ieeexplore.ieee.org/document/9703049))
  - 30 beats, 50% overlap — García-Isla 2021 ([PDF](https://re.public.polimi.it/retrieve/e0c31c12-af02-4599-e053-1705fe0aef77/Lupe_CinC_2021.pdf))
  - 85 beats with a 9-beat step — Yao 2024 ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11265054)), with Kisohara 2020 finding 85 beats optimal at 32×32 ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7298777/))
  - 600 RR — Hayano 2019 ([ADS](https://ui.adsabs.harvard.edu/abs/2019SPIE11050E..1OH/abstract))
  - Whole Holter scatter plots — Wu 2025 ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12603004/))
- Labels are always per window: AF present (Yao: at least 30 s of AF in the window), or "contains at least one A/V beat" (García-Isla). — sources above
- García-Isla 2021 contrasts its segment approach with "current beat classifiers [that] focus on single beat classification". This confirms the authors did not do per-beat Poincaré images. — [PDF](https://re.public.polimi.it/retrieve/e0c31c12-af02-4599-e053-1705fe0aef77/Lupe_CinC_2021.pdf)

### Inferences
- With a 50%-overlap segment detector plus "at least one ectopic" labelling, García-Isla's method is effectively a coarse sliding window. The student's version (window advanced by 1 beat, beat-anchored, own-point channel, 1 future RR) is a natural refinement rather than a new paradigm. Present it as such.
- Using the following RR interval (RR_{i+1}) makes the method non-causal by one beat. This is standard in inter-patient work (post-RR features since de Chazal 2004), so it is not a novelty point.

### Gaps
- Per-beat "local Poincaré features" in scalar form (local SD1/SD2, local RR ratios) almost certainly exist in the feature-engineering literature, but no specific citation was retrieved.

---

## Q4. How do the student's results compare with published inter-patient (DS1→DS2) results?

### Takeaway
A macro-F1 of 0.48–0.49 on N/S/V/F is **below** typical published inter-patient results. Classic feature-based methods have per-class F1 implying roughly 0.55–0.75 macro-F1 over N/S/V (lower when F is included). Independent re-implementations on GitHub report 4-class macro-F1 of about 0.40–0.59. The fusion gain of +0.013 is smaller than the seed SD (about 0.03), so with 3 seeds it is not statistically established.

### Cited Findings
Published DS2 results:

| Method | N | S | V | Overall acc. |
|---|---|---|---|---|
| Garcia et al. 2017 | Se 94.0, +P 98.0 | Se 62.0, +P 53.0 | Se 87.3, +P 59.4 | 92.4% |
| Lin & Yang 2014 | Se 91.0, +P 99.0 | Se 81.0, +P 31.0 | Se 86.0, +P 73.0 | 93.0% |

Source: Table III in Mousavi & Afghah, [arXiv 1812.07421](https://arxiv.org/pdf/1812.07421).

- The same table gives the seq2seq model of Mousavi & Afghah: S Se 88.94 / +P 92.57 and V Se 99.94 / +P 99.50 inter-patient. This is far above all other inter-patient reports and should be treated as an outlier. The F class was excluded and SMOTE was applied to DS1. — [arXiv 1812.07421](https://arxiv.org/pdf/1812.07421)
- Independent open-source re-implementations under DS1/DS2 report:
  - 4-class macro-F1 of 0.586 (per-class F1: N 0.937, S 0.517, V 0.875, F 0.017);
  - XGBoost 0.580 vs CNN 0.574;
  - CNN-LSTM 0.34–0.47 with RR features;
  - 0.396 for a 4-class baseline.
  - F-class F1 is near zero across projects because 372 of the 414 DS1 F beats come from record 208.
  - These are non-peer-reviewed GitHub reports. — [WebSearch summary of GitHub repos](https://github.com/janusaban/interpatient-ecg-classification), [readaloush/nabd](https://github.com/readaloush/nabd), [wujciak](https://github.com/wujciak/ecg-arrhythmia-classification), [Bakkarranna](https://github.com/Bakkarranna/ecg-arrhythmia-detection)

### Inferences
- My calculation from the Garcia 2017 Se/+P values gives F1 of about N 0.96, S 0.57 and V 0.71. That is a 3-class macro of about 0.75, or about 0.56 for 4 classes if F ≈ 0.
- My calculation from Lin & Yang 2014 gives F1 of about N 0.95, S 0.45 and V 0.79. That is a 3-class macro of about 0.73, or at least 0.55 for 4 classes.
- **The student's ResNet baseline (0.476) and fusion (0.489) are therefore roughly 0.06–0.10 below simple feature-based inter-patient baselines.** This suggests the baseline is under-tuned, for example in RR normalisation, class weighting or lead choice.
- The ordering ResNet < fusion is plausible, but the difference (0.013) is less than half of one seed SD. With 3 seeds, a paired test across seeds or a bootstrap over DS2 records is needed before claiming an improvement.
- Poincaré-only reaching 0.419 is consistent with the literature: RR timing alone carries most of the S/V signal but cannot separate V from S or detect F without morphology.
- Report per-class F1 and S/V Se/+P, the standard reporting in this literature. Consider also reporting 3-class (N/S/V) macro-F1, because F is nearly unlearnable under DS1/DS2.

### Gaps
- Exact per-class Se/+P values for de Chazal 2004, Mondéjar-Guerra 2019, Sellami & Hwang 2019, Niu 2020 and Wang 2021 were not extracted here. A sourced comparison table should be pulled from one of those papers or a review.
- No peer-reviewed paper reporting 4-class macro-F1 under DS1/DS2 was retrieved. Most papers report Se/+P per class, so macro-F1 comparisons need conversion.
