# Ideas: Wearable & Clinical AI Projects

A backlog of health-signal / medical-AI project ideas and their implementations.
Each implemented project lives in `projects/NN-name/` with its own README, a reproducible
pipeline, and recorded results.

Status legend: ✅ implemented · 🚧 in progress · ⬜ not started

## ECG & Arrhythmia
| # | Project | Gap it targets | Level | Status |
|---|---------|----------------|-------|--------|
| 01 | ECG heartbeat classification on MIT-BIH with 1D CNN + XGBoost for TinyML | High compute cost on microcontrollers | Beginner | ✅ [`projects/01-ecg-mitbih-tinyml`](projects/01-ecg-mitbih-tinyml) |
| 02 | Deep learning for single-lead vs 12-lead ECG diagnosis | 1-lead misses right-ventricular / ischemic changes | Beginner-Med | ⬜ |
| 03 | Baseline wander & noise reduction in portable ECG | Filtering can flatten P-waves / alter ST | Beginner | ⬜ |
| 04 | Early detection of hyperkalemia from T-wave morphology | Needs precise amplitude baseline | Intermediate | ⬜ |
| 05 | Poincaré plot analysis for HRV, fused with a 1D ResNet for beat classification | Struggles with complex multi-arrhythmia | Beginner | ✅ [`projects/05-poincare-hrv-arrhythmia`](projects/05-poincare-hrv-arrhythmia) |
| 06 | AI detection of silent myocardial infarction from long-term ECG | High false alarms from daily activity | Intermediate | ⬜ |
| 07 | QT interval prolongation monitoring via wearables | Diurnal HR variation alters QT | Beginner-Med | ⬜ |

## PPG & Blood Pressure
| # | Project | Gap it targets | Level | Status |
|---|---------|----------------|-------|--------|
| 08 | Cuff-less BP estimation from single-site PPG | Needs recalibration; fails with sudden changes | Beginner | ⬜ |
| 09 | Morphological feature extraction from PPG | Dicrotic notch vanishes in older / stiffer arteries | Beginner | ⬜ |
| 10 | PPG motion-artifact suppression using accelerometer | Aggressive filtering destroys the pulse | Intermediate | ⬜ |
| 11 | Arterial stiffness & vascular age from PPG | Vascular tone fluctuates (stress, caffeine) | Beginner-Med | ⬜ |
| 12 | Non-invasive continuous glucose estimation via NIR PPG | Low SNR; hydration masks glucose | Intermediate | ⬜ |
| 13 | Visibility-graph transforms for PPG waveforms | Graph construction heavy on low-power devices | Intermediate | ⬜ |
| 14 | Finger vs wrist PPG waveform fidelity comparison | Wrist PPG has ~4× more motion artifact | Beginner | ⬜ |

## Pulse Oximetry
| # | Project | Gap it targets | Level | Status |
|---|---------|----------------|-------|--------|
| 15 | Skin pigmentation effect on pulse oximeter accuracy | Calibration curves trained mostly on light skin | Beginner | ⬜ |
| 16 | Objective skin-tone quantification (Fitzpatrick scale) | Subjective charts are inconsistent | Beginner | ⬜ |
| 17 | Low perfusion index correction in pulse oximetry | Low AC/DC ratio → erratic SpO2 | Intermediate | ⬜ |
| 18 | Hypoxemia detection in darker skin pigmentation | Alarms miss occult hypoxemia | Beginner-Med | ⬜ |
| 19 | Multi-wavelength oximetry for methemoglobin / carboxyhemoglobin | Needs expensive multi-LED hardware | Intermediate | ⬜ |
| 20 | Ear-canal / ear-lobe vs wrist optical sensing fidelity | Ear devices less comfortable for daily wear | Beginner | ⬜ |

## Menstruation & Smartwatches
| # | Project | Gap it targets | Level | Status |
|---|---------|----------------|-------|--------|
| 21 | Menstrual cycle stage tracking via continuous temperature | Individual baselines, sleep disturbance | Beginner | ⬜ |
| 22 | Multi-parametric fertile-window prediction (temp, HRV, …) | Single-parameter tracking is unreliable | Beginner | ⬜ |
| 23 | Early PCOS screening from wearable data | PCOS presentation is heterogeneous | Intermediate | ⬜ |
| 24 | Wearable ear / vaginal biosensors vs wrist temperature | Intravaginal sensors are invasive | Beginner-Med | ⬜ |
| 25 | PMS symptom prediction from HRV | Subjective mood logging is inconsistent | Beginner-Med | ⬜ |
| 26 | Perimenopausal cycle irregularity tracking | Hot flashes cause transient temperature spikes | Intermediate | ⬜ |
| 27 | Circadian rhythm phase shifts during luteal phase | Sleep algorithms rarely calibrated for female physiology | Beginner | ⬜ |

## Clinical AI & Cases
| # | Project | Gap it targets | Level | Status |
|---|---------|----------------|-------|--------|
| 28 | Diabetic retinopathy detection from fundus images | Needs high-resolution tabletop cameras | Beginner | ⬜ |
| 29 | Sepsis early-warning system from real-time vitals | High alert fatigue | Intermediate | ⬜ |
| 30 | Pneumothorax & cardiomegaly detection on chest X-ray | Overfits to specific scanner models | Beginner-Med | ⬜ |
| 31 | Acoustic biomarkers for asthma & COPD (cough) | Background environmental noise | Beginner | ⬜ |
| 32 | Predicting sudden cardiac death using fragmented QRS | Manual fQRS identification is subjective | Intermediate | ⬜ |
| 33 | Sleep apnea screening with single-lead ECG | Can't separate central vs obstructive apnea | Beginner | ⬜ |
| 34 | Anemia screening from conjunctiva / nail-bed photos | Phone camera white balance & flash vary | Beginner | ⬜ |
| 35 | Stroke severity scoring (NIHSS) via computer vision | Needs good lighting & patient cooperation | Intermediate | ⬜ |

## Sex Differences & Channelopathies
| # | Project | Gap it targets | Level | Status |
|---|---------|----------------|-------|--------|
| 36 | Sex-specific in-silico mapping of ion-channel conductances from simulated ECGs (identifiability audit) | Channelopathy ECG-AI ignores sex; nobody has checked which channels are recoverable from an ECG in women vs men | Advanced | 🚧 [`projects/36-sex-specific-channel-mapping`](projects/36-sex-specific-channel-mapping) |
