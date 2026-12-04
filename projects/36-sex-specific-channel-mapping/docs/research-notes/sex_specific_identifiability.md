# Prior art: formal (local) identifiability of ventricular ion-channel conductances, stratified by sex

Claim under test: "a formal local identifiability analysis (sensitivity matrix / FIM / SVD / Cramér-Rao bounds / Brun collinearity indices) of ventricular ion-channel conductances from APs or (pseudo-)ECGs, performed SEPARATELY for male and female human ventricular models, comparing which conductances are identifiable in each sex." Student's result: with perfect endo/mid/epi APs, all 12 conductances were locally identifiable in both sexes. I_Kr was best identified. I_Ks and Ca-release were better identified in the female model, and I_to in the male. Condition number 476 (male) vs 228 (female).

**Overall verdict: appears novel as a specific combination. Parts are partially done.** I found no paper or preprint that runs a formal identifiability analysis (FIM, SVD of a sensitivity matrix, Cramér-Rao or collinearity) on ventricular ion-channel conductances separately for male and female models, and none that compares which conductances are identifiable in each sex. Each ingredient exists on its own:
- (a) SVD- or sensitivity-matrix-based identifiability of AP-model conductances, which is sex-agnostic: Jæger 2019, Sher 2013, Sarkar & Sobie 2010, Shotwell & Gray 2016, Lei 2022.
- (b) Sex-specific ventricular models with regression-type sensitivity analysis of arrhythmia outcomes, not identifiability: Doherty 2025, Sui 2026, Fogli Iseppe 2021, Bai 2025.
- (c) Sex-specific ECG-based inference: Camps/Holmes CinC 2025. It infers APD gradients, not conductances, and has no identifiability comparison.
- (d) The closest methodological analogue: a sex-separated FIM collinearity plus profile-likelihood identifiability analysis. It uses a reduced-order haemodynamic model, not ion channels (Lakshmikanthan et al. 2026, bioRxiv).

The student should cite all four strands and frame the contribution narrowly.

**Search coverage (be honest):**
- **Europe PMC REST API: worked.** It indexes PubMed/MEDLINE and PMC, plus preprints from bioRxiv, medRxiv and Research Square, and its default query covers open-access full text. About 25 query strings were run, including:
  - `(identifiability OR "Fisher information" OR "collinearity") AND (sex OR female OR male) AND (cardiac OR ventricular) AND ("action potential" OR "ion channel" OR conductance)`
  - `"sex-specific" AND "sensitivity analysis" AND ("action potential" OR "O'Hara")`
  - `identifiability AND ("action potential model" OR "cardiac electrophysiology model")`
  - `("Fisher information" OR "singular value decomposition" OR "Cramer-Rao") AND "action potential" AND conductance AND cardiac`
  - `("sex differences" OR "sex-specific") AND ("population of models" OR "populations of models") AND cardiac`
  - `(ToR-ORd OR "O'Hara-Rudy") AND (female OR "sex-specific") AND (ECG OR electrocardiogram)`
  - `(identifiability OR "inverse problem" OR "parameter estimation") AND (ECG OR electrocardiogram) AND ("ion channel" OR conductance OR "ionic current") AND (sex OR female)`
  - `"sensitivity matrix" AND ("action potential" OR electrocardiogram) AND (conductance OR "ion channel")`
  - `(collinearity OR "Brun") AND identifiability AND (cardiac OR heart)`
  - `"practical identifiability" AND (cardiac OR heart OR cardiomyocyte)`
  - `("sex differences" OR "sex-specific" OR female) AND ("global sensitivity" OR Sobol OR "sensitivity analysis") AND ("ion channel" OR "ionic current" OR conductance) AND (ventricular OR cardiomyocyte)`
  - `(identifiability OR "Fisher information" OR "Cramer-Rao" OR "collinearity index") AND ("Peirlinck" OR "Yang and Clancy" OR "sex-specific") AND (ventricular OR cardiomyocyte)`
  - `(identifiability OR "Fisher information") AND ("pseudo-ECG" OR electrocardiogram) AND ("ionic conductance" OR "maximal conductance" OR "channel conductance")`
  - `("Fisher information" OR identifiab*) AND (female AND male) AND ("ToR-ORd" OR "O'Hara")`
  - Several targeted title and author lookups.
- **Web search (general engine): worked.** Queries included:
  - "identifiability ion channel conductances male female ventricular cardiomyocyte models sensitivity matrix"
  - "Nishikimi 2026 ECG ion channel conductance inverse estimation"
  - "Sher 2013 local sensitivity analysis identifiable parameters cardiac ionic channel modelling"
  - "Sex-specific Cardiac Digital Twins human ventricular Computing in Cardiology 2025"
  - "Groenendaal 2015 Cell-specific cardiac electrophysiology models identifiability protocol"
- **CinC proceedings:** the CinC 2025 paper 164 PDF was retrieved from cinc.org/archives and read in full text.
- **Google Scholar: blocked.** It returned HTTP 302 (redirect to a bot check) and gave no results.
- **Semantic Scholar API: blocked.** It returned HTTP 429 "Too Many Requests" on every query, so no results.
- **bioRxiv and arXiv:** not searched directly. They were covered only through Europe PMC's preprint index (bioRxiv yes, arXiv no) and the web search.
- **Not searched separately:** Frontiers, PLoS CB, J Physiol and Phil Trans A were not searched as separate sites. Their content is in Europe PMC.
- **Residual risk:** a conference abstract, a thesis, or an arXiv-only paper could exist. Searching Google Scholar from an unblocked browser before publication is advised.

## Q1. Which published works do identifiability / sensitivity / parameter-recoverability analysis of cardiac AP-model conductances, and which use FIM, SVD or collinearity?

### Takeaway
Formal local identifiability of AP-model maximal conductances has prior art. Jæger, Wall & Tveito (2019) used an SVD of the ionic-current matrix, and Sher et al. (2013) used a local sensitivity plus SVD algorithm. Sarkar & Sobie (2010) used regression-matrix invertibility. Shotwell & Gray (2016) and Lei et al. (2022) did estimability analysis and optimal design. Groenendaal (2015), Whittaker (2020) and Johnstone (2016) are calibration and UQ work rather than FIM/SVD identifiability. None of these stratifies by sex.

### Cited Findings
- **Sarkar & Sobie (2010).** Sarkar AX, Sobie EA. "Regression analysis for constraining free parameters in electrophysiological models of cardiac cells." PLoS Comput Biol 2010. doi:10.1371/journal.pcbi.1000914.
  - Method: conductances in a human ventricular myocyte model are randomised, and multivariable regression gives an output-by-conductance sensitivity matrix. "if the number of linearly-independent outputs equals the number of inputs, the regression matrix can be inverted."
  - Result: "most ionic conductances could be specified with precision (R² > 0.77 for 12 out of 16 parameters)."
  - This is a global, regression-based analogue of a sensitivity-matrix identifiability analysis, on a single sex-agnostic model. — [Europe PMC record](https://doi.org/10.1371/journal.pcbi.1000914)
- **Related Sobie-lab regression work, all sex-agnostic:**
  - Sobie EA, Sarkar AX. "Regression methods for parameter sensitivity analysis: applications to cardiac arrhythmia mechanisms." IEEE EMBC 2011. doi:10.1109/iembs.2011.6091153 — [link](https://doi.org/10.1109/iembs.2011.6091153)
  - Sarkar AX, Sobie EA. "Quantification of repolarization reserve…" Heart Rhythm 2011. doi:10.1016/j.hrthm.2011.05.023 — [link](https://doi.org/10.1016/j.hrthm.2011.05.023)
  - Sarkar AX, Christini DJ, Sobie EA. J Physiol 2012. doi:10.1113/jphysiol.2011.223313 — [link](https://doi.org/10.1113/jphysiol.2011.223313)
- **Jæger, Wall & Tveito (2019).** Jæger KH, Wall S, Tveito A. "Detecting undetectables: Can conductances of action potential models be changed without appreciable change in the transmembrane potential?" Chaos 29, 2019. doi:10.1063/1.5087629.
  - The method is "founded on the singular value decomposition of a matrix consisting of the individual ionic currents. Small singular values of this matrix signify lack of parameter uniqueness."
  - "we quantify the identifiability of the maximum conductance[s]."
  - This is the closest methodological match to an SVD-based local identifiability of conductances from APs, but it is not sex-stratified. — [link](https://doi.org/10.1063/1.5087629)
- **Sher et al. (2013).** Sher AA, et al. "A local sensitivity analysis method for developing biological models with identifiable parameters: Application to cardiac ionic channel modelling." Future Generation Computer Systems 29(2):591–598, 2013. doi:10.1016/j.future.2011.09.006.
  - It introduces "a new singular value decomposition based algorithm for determining parameter identifiability in cardiac models."
  - It was applied to ten Tusscher 2004 I_K1 and Mahajan 2008 rabbit I_CaL, so it works at the level of channel kinetic parameters, not whole-cell conductance sets. — [Oxford CS record](https://www.cs.ox.ac.uk/publications/publication5397-abstract.html); [Nottingham repository](https://nottingham-repository.worktribe.com/output/3217579)
- **Shotwell & Gray (2016).** Shotwell MS, Gray RA. "Estimability analysis and optimal design in dynamic multi-scale models of cardiac electrophysiology." J Agric Biol Environ Stat 2016. doi:10.1007/s13253-016-0244-7.
  - It covers D-optimal design across experiment types and an improved "sensitivity plot" for parameter estimability.
  - It is demonstrated on a Hodgkin-Huxley-type cell model with single-cell stimulation, AP propagation and voltage clamp. — [link](https://doi.org/10.1007/s13253-016-0244-7)
- **Lei et al. (2022).** Lei CL, Clerx M, Gavaghan DJ, Mirams GR. "Model-driven optimal experimental design for calibrating cardiac electrophysiology models." bioRxiv 2022. doi:10.1101/2022.11.01.514669.
  - It designs voltage-clamp and current-clamp protocols "to better identify cell-specific maximum conductance values for each major current type."
  - Sex-agnostic. — [link](https://doi.org/10.1101/2022.11.01.514669)
- **Whittaker et al. (2020).** Whittaker DG, Clerx M, Lei CL, Christini DJ, Mirams GR. "Calibration of ionic and cellular cardiac electrophysiology models." WIREs Syst Biol Med 2020. doi:10.1002/wsbm.1482.
  - A review of calibration approaches at the ion-channel and AP scales. It is indexed with identifiability as a topic, but it is a review, not a sex-stratified analysis. — [link](https://doi.org/10.1002/wsbm.1482)
- **Whittaker et al. (2022).** Whittaker DG, et al. "Ion channel model reduction using manifold boundaries." J R Soc Interface 2022. doi:10.1098/rsif.2022.0193.
  - It uses MBAM, an FIM/information-geometry method, at the ion-channel kinetic scale, and "improves parameter identifiability." — [link](https://doi.org/10.1098/rsif.2022.0193)
- **Daly et al.** Daly AC, Gavaghan D, Cooper J, Tavener S. "Inference-based assessment of parameter identifiability in nonlinear biological models." J R Soc Interface 2018. doi:10.1098/rsif.2018.0318 — [link](https://doi.org/10.1098/rsif.2018.0318)
  - Also Daly et al. "Hodgkin-Huxley revisited…" R Soc Open Sci 2015. doi:10.1098/rsos.150499 — [link](https://doi.org/10.1098/rsos.150499)
- **Johnstone et al. (2016).** Johnstone RH, et al. "Uncertainty and variability in models of the cardiac action potential: Can we build trustworthy models?" J Mol Cell Cardiol 2016. doi:10.1016/j.yjmcc.2015.11.018.
  - Bayesian inference of distributions for "maximal current densities". This is UQ, not FIM/SVD. — [link](https://doi.org/10.1016/j.yjmcc.2015.11.018)
- **Groenendaal et al. (2015).** Groenendaal W, et al. "Cell-specific cardiac electrophysiology models." PLoS Comput Biol 11(4):e1004242, 2015. doi:10.1371/journal.pcbi.1004242.
  - It designs protocols (stochastic current clamp plus multi-step voltage clamp) and fits guinea-pig myocyte-specific conductances with a genetic algorithm.
  - Web search did not surface an explicit FIM/SVD identifiability analysis in it. — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4415772/)
- **Jæger/Tveito drug-inversion line (hiPSC-CM optical data), all sex-agnostic:**
  - Tveito A, et al. Sci Rep 2018. doi:10.1038/s41598-018-35858-7 — [link](https://doi.org/10.1038/s41598-018-35858-7)
  - Jæger KH, et al. Front Pharmacol 2019. doi:10.3389/fphar.2019.01648 — [link](https://doi.org/10.3389/fphar.2019.01648)
  - Jæger KH, et al. Front Pharmacol 2020. doi:10.3389/fphar.2020.569489 — [link](https://doi.org/10.3389/fphar.2020.569489)
- **Pouranbarani et al.** Pouranbarani E, Weber dos Santos R, Nygren A. PLoS One 2019. doi:10.1371/journal.pone.0225245. Multi-objective fitting adds a membrane-resistance objective to improve conductance recovery. Sex-agnostic. — [link](https://doi.org/10.1371/journal.pone.0225245)
- **Simitev et al. (2025).** Simitev RD, et al. "A large population of cell-specific action potential models replicating fluorescence recordings of voltage in rabbit ventricular myocytes." R Soc Open Sci 2025. doi:10.1098/rsos.241539. Rabbit, not sex-stratified. — [link](https://doi.org/10.1098/rsos.241539)
- **Mendez et al. (2024).** Mendez MJ, et al. "Reconstructing ventricular cardiomyocyte dynamics and parameter estimation using data assimilation." Biophys J 2024. doi:10.1016/j.bpj.2024.10.018 — [link](https://doi.org/10.1016/j.bpj.2024.10.018)

### Inferences
- The student's method family (local sensitivity matrix, SVD, condition number, identifiability of 12 maximal conductances from APs) is well-established. Jæger 2019 is the most direct precedent for "SVD shows which conductances are identifiable from the AP," and Sher 2013 for SVD-based local identifiability in cardiac models.
- The student should not claim the method as novel. The novelty, if any, lies in the sex-stratified comparison and in the multi-cell-type (endo/mid/epi) observation set.
- An identifiability result where "all 12 conductances are locally identifiable from perfect APs" is consistent with Sarkar & Sobie 2010, where 12 of 16 conductances were well constrained using multiple outputs. Jæger 2019 reports that some conductances can be poorly identifiable from a single AP. The student should discuss why using three cell types (endo/mid/epi) helps.

### Gaps
- Not individually verified in this session: whether Groenendaal 2015, Kernik 2019, Krogh-Madsen 2016, Britton 2013 or Pathmanathan's work contain explicit FIM/SVD/collinearity identifiability analyses. Semantic Scholar and Google Scholar were blocked, and time was limited.
- No cardiac AP paper using Brun et al. (2001) collinearity indices for conductances was found. Europe PMC "collinearity AND identifiability AND cardiac" returned only haemodynamic models (Argus 2022) and the Lakshmikanthan 2026 preprint.
- Whether Lei 2022 has a final journal version, and whether its design criterion is FIM-based, was not confirmed from the abstract.

## Q2. Has any identifiability or sensitivity analysis been stratified by sex (male vs female cardiomyocyte or ventricular models)?

### Takeaway
Sex-stratified sensitivity analyses exist. They use regression or logistic regression of arrhythmia or EAD outcomes on conductances in male and female populations (Doherty 2025; Sui 2026; Fogli Iseppe 2021; Bai 2025). None performs a formal identifiability analysis of conductances (FIM/SVD/CRB/collinearity) per sex. The only sex-separated formal identifiability pipeline found (FIM collinearity plus profile likelihood) is for a reduced-order circulation model: Lakshmikanthan et al. 2026.

### Cited Findings
- **Lakshmikanthan et al. (2026): closest methodological analogue, but not ion channels.** Lakshmikanthan A, Plappert F, Shen W, Oomen PJ. "Representing Sex in Cardiovascular Models: Calibrating Reference Parameters from Healthy Cohorts." bioRxiv 2026. doi:10.64898/2026.09.17.752488.
  - They "calibrated a closed-loop reduced order model of the heart and circulation separately for healthy female and male populations."
  - They used "global sensitivity analysis (Sobol's method), collinearity screening (Fisher information matrix), and profile-likelihood identifiability analysis."
  - Parameters "deemed sensitive and identifiable for each sex" numbered "ten for women and 9 for men."
  - This is sex-separated formal identifiability with sex-dependent identifiable subsets, but for haemodynamic parameters, not ventricular ion-channel conductances. — [Europe PMC / bioRxiv DOI](https://doi.org/10.64898/2026.09.17.752488)
- **Doherty et al. (2025).** Doherty I, Shetty R, Ni H, Morotti S, Grandi E. "Exploring the mechanisms of sex-specific proarrhythmia in long QT syndrome through computational modeling." Am J Physiol Heart Circ Physiol 2025. doi:10.1152/ajpheart.00792.2024.
  - ToR-ORd, plus O'Hara-Rudy and Grandi-Bers, with sex-specific parameterisations. Populations of models per sex.
  - "Using logistic regression analysis, we identified key ionic predictors of EAD susceptibility." GCaL and GNCX were positive predictors and GKr negative "across both sexes."
  - This is sex-stratified sensitivity of an outcome (EADs). It is not identifiability of conductances from APs or ECG. — [link](https://doi.org/10.1152/ajpheart.00792.2024); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12034239)
- **Sui et al. (2026).** Sui F, Yan D, Meng X, Duan C, Zhang Y, Gao W, Song Z. "Sex-specific virtual population for the prediction and assessment of arrhythmia risk." Europace 2026. doi:10.1093/europace/euag133.
  - Male and female virtual cohorts in a 1D ventricular cable with pseudo-ECG, "integrating sex-specific ionic conductance backgrounds and acute sex-hormone modulation."
  - "Drivers were analysed using regression and channel-sensitivity analysis."
  - This is sex-stratified sensitivity of proarrhythmic risk using pseudo-ECG, not identifiability. It is the nearest sex-stratified pseudo-ECG plus channel-sensitivity paper. — [link](https://doi.org/10.1093/europace/euag133)
- **Holmes et al. (2025).** Holmes M, Wang ZJ, Doste R, Camps J, Martinez-Navarro H, Smith H, Tomek J, Rodriguez B. "Sex-specific human electromechanical multiscale in-silico models for virtual therapy evaluation." J Mol Cell Cardiol Plus 2025. doi:10.1016/j.jmccpl.2025.100479. bioRxiv doi:10.1101/2025.03.14.643310.
  - Sex-specific ToR-ORd conductances were calibrated from protein/mRNA expression, with "validation, verification and uncertainty evaluation."
  - "ECGs sex-differences are primarily explained by ionic currents."
  - No identifiability analysis is reported in the abstract. — [link](https://doi.org/10.1016/j.jmccpl.2025.100479); [bioRxiv](https://doi.org/10.1101/2025.03.14.643310)
  - A web-search snippet reports male (N = 947) and female (N = 944) virtual populations — [bioRxiv full text](https://www.biorxiv.org/content/10.1101/2025.03.14.643310v1.full)
- **Yang & Clancy (2012).** Yang PC, Clancy CE. "In silico prediction of sex-based differences in human susceptibility to cardiac ventricular tachyarrhythmias." Front Physiol 2012. doi:10.3389/fphys.2012.00360. Sex-specific O'Hara-Rudy-type scaling. No identifiability. — [link](https://doi.org/10.3389/fphys.2012.00360)
- **Peirlinck et al. (2021).** Peirlinck M, Sahli Costabal F, Kuhl E. "Sex differences in drug-induced arrhythmogenesis." Front Physiol 2021. doi:10.3389/fphys.2021.708435. Sex-specific O'Hara-Rudy conductance scaling. No identifiability analysis per the indexed record. — [link](https://doi.org/10.3389/fphys.2021.708435)
- **Fogli Iseppe et al. (2021).** Fogli Iseppe A, Ni H, Zhu S, Zhang X, Coppini R, Yang PC, et al. "Sex-specific classification of drug-induced Torsade de Pointes susceptibility using cardiac simulations and machine learning." Clin Pharmacol Ther 2021. doi:10.1002/cpt.2240. Machine learning on sex-specific simulations. No identifiability. — [link](https://doi.org/10.1002/cpt.2240)
- **Bai et al. (2025).** Bai J, Wang W, Zhang X, Lu H, Zhang H, Panfilov AV, Zhao J. "Digital twin for sex-specific identification of class III antiarrhythmic drugs…" PLoS Comput Biol 2025. doi:10.1371/journal.pcbi.1013154.
  - Atrial model with 5,663 male and 6,184 female populations and sex-dependent SVMs. "Gender differences in drug responses were attributed to lower IK1, INa, and Ito in females."
  - "Identification" here means drug classification, not parameter identifiability. — [link](https://doi.org/10.1371/journal.pcbi.1013154)
- **Herrera et al. (2025).** Herrera NT, et al. "Mechanistic insights into sex differences in atrial electrophysiology… through sex-specific computational models." J Physiol 2025. doi:10.1113/jp289425. Atrial; sensitivity-type analysis. — [link](https://doi.org/10.1113/jp289425)
- **Hellgren et al. (2023).** Hellgren KT, Ni H, Morotti S, Grandi E. "Predictive male-to-female translation of cardiac electrophysiological response to drugs." JACC Clin EP 2023. doi:10.1016/j.jacep.2023.08.016. Regression-based cross-sex translator, not identifiability. — [link](https://doi.org/10.1016/j.jacep.2023.08.016)
- **Shetty et al. (2025).** Shetty R, et al. "Development and clinical validation of a cross-sex translator of ECG drug responses." JACC Clin EP 2025. doi:10.1016/j.jacep.2025.05.015 — [link](https://doi.org/10.1016/j.jacep.2025.05.015)
- **Dominguez-Gomez et al. (2024).** Dominguez-Gomez P, et al. "Fast and accurate prediction of drug induced proarrhythmic risk with sex specific cardiac emulators." npj Digit Med 2024. doi:10.1038/s41746-024-01370-8. Emulators of sex-specific models. No identifiability per the indexed record. — [link](https://doi.org/10.1038/s41746-024-01370-8)
- **Gonzalez-Martin et al. (2023).** Gonzalez-Martin P, et al. "Ventricular anatomical complexity and sex differences impact predictions from electrophysiological computational models." PLoS One 2023. doi:10.1371/journal.pone.0263639 — [link](https://doi.org/10.1371/journal.pone.0263639)

### Inferences
- The specific claim, "identifiability of conductances differs by sex (I_Ks and Ca-release better in female, I_to better in male; condition number 476 vs 228)", has no direct precedent in the indexed literature. It is mechanistically plausible: it follows from sex-dependent conductance baselines changing each current's relative contribution to the AP. That is consistent with Doherty 2025 and Holmes 2025 reporting lower repolarisation reserve (lower K+ currents) and stronger Ca handling in females.
- Lakshmikanthan 2026 is the best "someone has done sex-separated formal identifiability" citation. The student should cite it as a methodological precedent in another cardiovascular subsystem and position their work as its ion-channel/EP counterpart.
- Doherty 2025 and Sui 2026 are the most likely reviewer objections ("sex-stratified sensitivity has been done"). The distinction to make is sensitivity of an outcome (EAD or arrhythmia risk) versus local identifiability or recoverability of conductances from observations (FIM rank, conditioning, CRB).

### Gaps
- Sui et al. 2026 full text was not read. It is possible that its "channel-sensitivity analysis" includes something like a sensitivity matrix of pseudo-ECG biomarkers per sex. Only the abstract was checked, and it should be read before publication.
- Not verified in this session: Gaborit 2010 (human ventricular sex-differential channel expression data), Varshneya et al., Lancaster & Sobie 2016, Llopis-Lorente 2023, Pueyo, Kurata, Ridder 2020, Ni/Grandi atrial, and Tomek sex-specific work. None surfaced in identifiability-focused queries.
- The "Ahrens-Nicklas 2009 regression of sex-specific" item in the brief could not be matched to a sex-specific regression paper. Not found.

## Q3. Has identifiability of conductances from the ECG (not just the AP) been analysed, and is any of it sex-stratified?

### Takeaway
ECG-based personalisation of repolarisation is established: Camps 2025, Malik 2026, Qian 2025, Gillette-style pipelines. It typically infers APD gradients or a reduced set of EP or ionic parameters using history matching or ABC with sensitivity screening, not a formal FIM/SVD identifiability of individual conductances. The one sex-specific ECG-inference work (Camps, Holmes et al., CinC 2025) infers APD gradients and conduction parameters, not conductances, and does not compare identifiability between sexes.

### Cited Findings
- **Camps, Holmes et al. (2025, CinC).** Camps J, Holmes M, Doste R, Berg LA, Wang ZJ, Rodriguez B. "Sex-specific cardiac digital twins of human ventricular electrophysiology using 12-lead ECG and MRI." Computing in Cardiology 2025, vol 52. doi:10.22489/CinC.2025.164.
  - It uses "a dictionary of action potential models generated using sex-specific electrophysiology characteristics implemented on the ToR-ORd cellular model… by calibrating the ionic conductances using relative mRNA expression ratios." The dictionary is built "by varying the models' slow delayed rectifier potassium current (IKs)."
  - The inferred parameters are "conduction speeds… and action potential duration (APD) gradients and ranges," inferred by SMC-ABC with an Eikonal model and pseudo-ECG.
  - It covers three subjects (two female, one male). There is no FIM/SVD/identifiability analysis of conductances. Verified from the full-text PDF. — [CinC archive PDF](https://cinc.org/archives/2025/pdf/CinC2025-164.pdf); [program page](https://cinc.org/2025/Program/accepted/164.html)
- **Camps et al. (2025, MedIA).** Camps J, Wang ZJ, Doste R, Berg LA, Holmes M, Lawson B, Tomek J, et al. "Harnessing 12-lead ECG and MRI data to personalise repolarisation profiles in cardiac digital twin models for enhanced virtual drug testing." Med Image Anal 100:103361, 2025. doi:10.1016/j.media.2024.103361. The precursor method, built on male data per the CinC paper. — [link](https://doi.org/10.1016/j.media.2024.103361)
- **Malik et al. (2026).** Malik S, Cicci L, … Plank G, Kanagaratnam P, Niederer SA. "Body surface potential driven personalisation of electrophysiological digital twins in hypertrophic cardiomyopathy." PLoS Comput Biol 2026. doi:10.1371/journal.pcbi.1014555.
  - 17 HCM patients and a 252-electrode BSP vest. A reaction-Eikonal formulation is coupled to ToR-ORd-dynCl.
  - "Emulator-based Bayesian history matching… with staged calibration of QRS and T-wave morphology informed by targeted sensitivity analysis."
  - "Exploratory analysis revealed… associations between inferred EP parameters and patient demographics."
  - Not a sex-stratified identifiability analysis. — [link](https://doi.org/10.1371/journal.pcbi.1014555)
- **Qian et al. (2025).** Qian S, Ugurlu D, Fairweather E, … "Developing cardiac digital twin populations powered by machine learning provides electrophysiological insights in conduction and repolarization." Nat Cardiovasc Res 2025. doi:10.1038/s44161-025-00650-0. It covers 3,461 UK Biobank twins. Per the web-search summary, sex differences in QRS duration were explained by anatomy. It is not an identifiability analysis of conductances. — [link](https://doi.org/10.1038/s44161-025-00650-0); [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12084159/)
- **Gima & Rudy (2002).** Gima K, Rudy Y. "Ionic current basis of electrocardiographic waveforms: a model study." Circ Res 2002. doi:10.1161/01.res.0000016960.61087.86. The classic pseudo-ECG study of how ionic currents shape ECG waveforms. Not a formal identifiability analysis, and not sex-specific. — [link](https://doi.org/10.1161/01.res.0000016960.61087.86)
- **Salvador et al. (2024).** Salvador M, Kong F, Peirlinck M, et al. "Digital twinning of cardiac electrophysiology for congenital heart disease." J R Soc Interface 2024. doi:10.1098/rsif.2023.0729 — [link](https://doi.org/10.1098/rsif.2023.0729)
- **Surveys and surrogates for ECG-to-parameter inverse problems:**
  - Survey: "Solving the inverse problem of electrocardiography for cardiac digital twins: a survey." arXiv:2406.11445 — [link](https://arxiv.org/html/2406.11445v4)
  - Centofanti, Ziarelli, Scacchi, Pavarino. MOX Report 37/2026: a neural latent-dynamics surrogate for estimating physiological parameters from surface ECG — [link](https://www.mate.polimi.it/biblioteca/add/qmox/37-2026.pdf)
- **Rahmani et al. (2026).** Rahmani S, et al. "A cohort-based global sensitivity benchmark of MRI-derived whole-heart electromechanical models in healthy hearts." bioRxiv 2026. doi:10.64898/2026.03.27.714701. A global sensitivity analysis, not sex-stratified per the title and record. — [link](https://doi.org/10.64898/2026.03.27.714701)

### Inferences
- No identified work computes a FIM or SVD for individual ventricular conductances from (pseudo-)ECGs, and no work does so per sex. If the student extends the AP result to pseudo-ECGs, that extension is also novel as far as these searches reach. Expect strong loss of identifiability, because ECG inference pipelines (Camps, Malik) deliberately reduce to APD gradients or low-dimensional repolarisation parameters.
- Camps/Holmes CinC 2025 is the most important citation for "sex-specific ToR-ORd plus ECG inference". It shows the sex-specific ECG-to-model pipeline exists, but at the APD/conduction level, without a conductance-identifiability comparison.

### Gaps
- "Nishikimi 2026 inverse ECG-to-conductance" (from the brief) could not be located by web search. No such author or paper surfaced, so it may be mis-cited or not indexed.
- Mincholé 2019, Lyon, Dhanjal, Zhou ("ECG biomarkers of ionic current changes"), Sánchez de la Nava, Gillette 2021 and Pezzuto were not individually verified in this session. None appeared in the identifiability-plus-ECG-plus-sex Europe PMC queries.
- Full texts of Malik 2026 and Qian 2025 were not checked for per-sex parameter-recoverability results.
