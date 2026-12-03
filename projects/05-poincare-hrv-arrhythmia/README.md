# 05 · Poincaré Plot + 1D ResNet Fusion for Arrhythmia Classification

| | |
|---|---|
| **Background** | Poincaré plots (RR[n] against RR[n+1]) give non-linear geometric HRV metrics (SD1, SD2) used to assess autonomic function. |
| **Limitation** | Whole-recording Poincaré diagrams blur together when several arrhythmias are mixed in one record. |
| **This project** | Draw a *local* Poincaré image for every beat, encode it with a small 2D CNN, and fuse it with a 1D ResNet on the beat waveform to classify each beat. |

The pipeline downloads MIT-BIH records from PhysioNet, cleans the ECG, detects R-peaks, computes RR
intervals and HRV metrics, writes Poincaré plots, and trains three beat classifiers with identical
data and settings: the waveform-only **1D ResNet**, the **Poincaré-only** CNN, and their **fusion**.

## What's here

```
setup.sh, requirements.txt   virtual environment + wfdb, biosppy, torch, ...
ecgpipe/download.py          fetch records (.dat/.hea/.atr) from PhysioNet with wfdb
ecgpipe/preprocess.py        median-filter baseline removal, 60 Hz notch, 0.5–40 Hz band-pass
ecgpipe/rpeaks.py            R-peaks (biosppy Pan-Tompkins++, snapped to the QRS extremum), RR intervals, detector Se/+P
ecgpipe/poincare.py          SD1/SD2/SDNN/RMSSD and Poincaré plot images (whole record and 5-min windows)
ecgpipe/beats.py             beat windows, AAMI labels, RR features, per-beat RR context, local median-beat template
ecgpipe/model.py             1D ResNet, Poincaré rasteriser + 2D CNN, fusion head
ecgpipe/train.py             patient-wise validation, class weighting, early stopping, metrics and plots
ecgpipe/prepare.py           per-record processing and dataset assembly
prepare_data.py              CLI: download -> clean -> R-peaks -> RR -> Poincaré plots -> beats dataset
train_model.py               CLI: train one model kind
run_pipeline.py              CLI: both of the above in one go
compare_models.py            CLI: train resnet1d, poincare and fusion on the same split and tabulate them
summarize_runs.py            CLI: mean ± SD over several comparison runs (seeds)
predict.py                   CLI: classify every beat of a record, write a CSV, time inference
results/                     small committed results from the run reported below
```

## Install

```bash
./setup.sh          # creates .venv and installs requirements (default PyTorch wheel)
```

```bash
./setup.sh --cpu    # same, with the smaller CPU-only PyTorch wheel
```

```bash
source .venv/bin/activate
```

`biosppy` imports `peakutils` without declaring it, so it is listed in `requirements.txt` explicitly.

## Run it

Quick look at one record (208 has many PVCs and fusion beats), with a random beat-level split:

```bash
python run_pipeline.py --records 208 --epochs 10
```

The experiment reported below: all 44 non-paced MIT-BIH records, trained on DS1 and tested on the
22 DS2 patients the models never see (the de Chazal inter-patient split):

```bash
python prepare_data.py --records 101 106 108 109 112 114 115 116 118 119 122 124 201 203 205 207 208 209 215 220 223 230 100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234
```

```bash
python compare_models.py --split record --min-class-count 50 --epochs 15 --patience 5 --test-records 100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234
```

Repeat with other seeds and summarise (the table below uses seeds 42, 1 and 2):

```bash
for s in 1 2; do python compare_models.py --split record --min-class-count 50 --epochs 15 --patience 5 --seed $s --comparison-out outputs/comparison_seed$s --test-records 100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234; done
```

```bash
python summarize_runs.py outputs/comparison outputs/comparison_seed1 outputs/comparison_seed2
```

Classify every beat of a record with a trained model:

```bash
python predict.py --record 233 --model-path outputs/comparison/fusion.pt
```

### Main options

| Option | Default | Meaning |
|---|---|---|
| `--records` | `208` | MIT-BIH records to download and process |
| `--detector` | `pantompkins` | R-peak detector: `pantompkins` (Pan-Tompkins++), `hamilton`, `engzee` |
| `--notch` | `60` | mains notch in Hz (50 for European recordings, 0 to skip) |
| `--context-beats` | `32` | RR intervals drawn into each beat's Poincaré image |
| `--model` | `fusion` | `resnet1d`, `poincare` or `fusion` |
| `--split` | `random` | `random` (beat-level, optimistic) or `record` (whole patients held out) |
| `--test-records` / `--val-records` | – | patient-wise test set; validation records are picked automatically if not given |
| `--class-weight` | `sqrt` | loss weights `1/sqrt(n)`, `inverse` (`1/n`) or `none` |
| `--min-class-count` | `10` | drop classes with fewer beats (Q has only 11 beats in the 44 records) |
| `--no-template` / `--no-rr` | off | ablations: drop the median-beat channel / the RR features |

## Results

Trained on DS1 (22 patients), tested on DS2 (22 *different* patients), 3 seeds per model
(42, 1, 2). Macro-F1 is over the four classes present in DS2 (N, S, V, F); Q has 11 beats in
total and is dropped. Validation records are whole DS1 patients (101 114 115 207 223 for seeds 42
and 1; 108 118 205 215 for seed 2). R-peaks come from our own detector, not the annotations.

| Model | Params | Accuracy | Macro-F1 (mean ± SD) | Per seed | N F1 | S Se / +P / F1 | V Se / +P / F1 | F F1 |
|---|---|---|---|---|---|---|---|---|
| 1D ResNet | 553k | 0.890 ± 0.038 | 0.476 ± 0.033 | 0.461 / 0.514 / 0.452 | 0.94 | 0.12 / 0.15 / 0.12 | 0.89 / 0.77 / 0.82 | 0.02 |
| Poincaré CNN only | 28k | 0.896 ± 0.008 | 0.419 ± 0.021 | 0.426 / 0.435 / 0.395 | 0.95 | 0.04 / 0.19 / 0.07 | 0.86 / 0.53 / 0.65 | 0.00 |
| **Fusion** | 580k | 0.896 ± 0.030 | **0.489 ± 0.032** | 0.498 / 0.516 / 0.454 | 0.94 | 0.11 / 0.19 / 0.14 | 0.90 / 0.82 / 0.85 | 0.02 |

![Per-class F1](results/per_class_f1.png)

What this shows:

- **Fusion is at least as good as the waveform-only ResNet on every seed**, but the margin is
  small: +0.037, +0.002 and +0.002 macro-F1. Seed-to-seed spread (SD ≈ 0.03) is as large as the gap,
  so three seeds do not establish a reliable improvement. The clearest gain is V positive
  predictivity (0.82 vs 0.77). The Poincaré context mostly helps reject beats that only *look*
  ventricular.
- **The Poincaré image alone is not enough.** With 28k parameters it matches N, finds 86% of
  V beats at low precision, and misses almost all S beats.
- **S and F remain unsolved.** Supraventricular beats look like normal beats and only differ in
  timing relative to *that patient's* rhythm. Fusion beats are rare in DS1 (most come from one
  record, 208). This is the known hard part of the inter-patient split.
- **Single runs mislead.** An earlier single run of the same code gave the ResNet 0.520. That is
  why the table reports three seeds.
- **Comparison with project 01:** [TinyECGNet](../01-ecg-mitbih-tinyml) reaches macro-F1 0.81
  over N, S and V (S sensitivity 0.66) with 2k parameters. Over the same three classes, fusion here
  gets (0.94 + 0.14 + 0.85) / 3 ≈ 0.64. Two differences explain most of the gap. Project 01 subtracts
  the patient's median beat and uses rhythm-relative RR ratios, both of which target S directly.
  Project 01 also uses the annotated R-peak positions, while this pipeline detects its own. The
  obvious next step is to feed this fusion model project 01's template-difference channel and
  rhythm-relative RR features, and see whether the Poincaré branch still adds anything.

Other numbers from the same run:

| | |
|---|---|
| R-peak detection, 44 records | Se 0.9941, +P 0.9941 (100,137 TP, 594 FP, 596 FN; 150 ms tolerance) |
| Beats in the dataset | 100,241 (N 90,066 · S 2,757 · V 6,616 · F 791 · Q 11) |
| Inference (fusion, 4-core CPU) | 2.2 ms per beat one at a time, 0.43 ms per beat batched |
| `predict.py` on record 233 (seed 42 fusion) | 95.2% agreement with the reference labels |

Committed in [`results/`](results): `summary.md/json` (the table), `per_class_f1.png`,
`runs/seed*_<model>.json` (full metrics, confusion matrices and training curves per run),
`fusion_seed42_confusion_matrix.png`, `beat_poincare_examples.png` (what the models see),
`dataset_summary.json`, and record 208's cleaning and Poincaré plots.

![Record 208 Poincaré plot](results/record_208/poincare.png)

Record 208 shows the limitation this project targets. In one whole-record Poincaré diagram,
normal, ventricular and fusion beats overlap. The per-beat local image keeps only the last 32
intervals and marks where the current beat sits, which separates V beats well but still not S.

## Outputs

```
outputs/records/<rec>/cleaning.png            raw vs cleaned ECG with detected, labelled R-peaks
outputs/records/<rec>/poincare.png            whole-record Poincaré plot with SD1/SD2 ellipse, coloured by beat class
outputs/records/<rec>/poincare_windows/       one Poincaré plot per 5-minute window
outputs/records/<rec>/rr_intervals.csv        every RR interval with its label and validity flag
outputs/records/<rec>/summary.json            detector Se/+P, HRV metrics (whole record and per window), beat counts
outputs/beats_dataset.npz                     beats, templates, RR features, RR contexts, labels, record ids
outputs/beat_poincare_examples.png            what the models see for a few beats of each class
outputs/training/<model>/                     train_model.py: training curves, confusion matrix, metrics.json, report
models/<model>.pt                             train_model.py: best checkpoint (by validation macro-F1) with its config
outputs/comparison/                           compare_models.py: comparison.md / .json, per-class F1 chart,
                                              and per model <model>/ (as above) and <model>.pt
outputs/summary/                              summarize_runs.py: mean ± SD table and chart over runs
outputs/predictions/<rec>.csv                 per-beat prediction, confidence and class probabilities
```

## How it works

- **Cleaning:** a 200 ms then 600 ms median filter estimates and removes baseline wander; a 60 Hz
  notch removes mains hum; a zero-phase 4th-order Butterworth band-pass keeps 0.5–40 Hz.
- **R-peaks:** biosppy's Pan-Tompkins++ segmenter, then each detection is moved to the largest
  absolute deflection within ±50 ms so negative-QRS beats (many PVCs) are centred too. Across the 44
  records this finds 99.4% of annotated beats with 99.4% positive predictivity (150 ms tolerance).
  Hamilton missed about half the PVCs in records 208 and 221. Record 208 remains the hardest
  (Se 0.918): Pan-Tompkins++ places some detections more than 150 ms from the annotated beat.
- **Labels:** each detected peak takes the AAMI class (N, S, V, F, Q) of the nearest annotated beat
  within 150 ms; unmatched peaks are kept for RR timing but not used as training beats.
- **Beat input:** 0.25 s before to 0.45 s after the R-peak, resampled to 256 points, z-scored. A
  second channel holds the median of the patient's previous 32 beats (the local "normal" beat), so the
  network can compare each beat with that patient's own baseline. No labels are used to build it.
- **Per-beat Poincaré image:** the 32 RR intervals before the beat plus the one after it, divided by
  the record's median RR, are drawn as Gaussian blobs on a 48 × 48 grid (0.3–2.0 × median RR).
  Channel 0 is the cloud of recent (RR[n], RR[n+1]) points; channel 1 is the beat's own point. The
  image is rasterised on the fly inside the model, so nothing is stored per beat. SD1, SD2 and
  SD1/SD2 of the same context are appended to the CNN features.
- **Models:** the 1D ResNet has a stride-2 stem and three stages of two residual blocks (32, 64, 128
  channels). The Poincaré branch is a three-layer 2D CNN (16, 32, 64 channels). The fusion head
  concatenates the branch features with 4 RR features (pre-RR, post-RR, local mean RR, and pre-RR ÷
  local mean) and applies a 64-unit MLP.
- **Training:** AdamW with a cosine learning-rate schedule and waveform augmentation (gain, noise,
  ±5-sample shifts, RR jitter). Validation is a set of *whole DS1 patients*, picked so that training
  keeps at least 70% of each class. Picking checkpoints on beats from training patients rewarded
  memorising those patients. Early stopping uses validation macro-F1, and the loss uses
  `1/sqrt(class count)` weights. Full inverse-frequency weights made the models flood rare classes
  with false positives.

## Disclaimer

Research and teaching code. It is not a medical device and must not be used for diagnosis.

## References

- Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. *IEEE Eng Med Biol* 2001;20(3):45–50.
- Goldberger AL et al. PhysioBank, PhysioToolkit, and PhysioNet. *Circulation* 2000;101(23):e215–e220.
- de Chazal P, O'Dwyer M, Reilly RB. Automatic classification of heartbeats using ECG morphology and heartbeat interval features. *IEEE Trans Biomed Eng* 2004;51(7):1196–1206.
- ANSI/AAMI EC57: Testing and reporting performance results of cardiac rhythm and ST segment measurement algorithms.
- Brennan M, Palaniswami M, Kamen P. Do existing measures of Poincaré plot geometry reflect nonlinear features of heart rate variability? *IEEE Trans Biomed Eng* 2001;48(11):1342–1347.
- Imtiaz MN, Khan N. Pan-Tompkins++: a robust approach to detect R-peaks in ECG signals. *IEEE BIBM* 2022.
- He K, Zhang X, Ren S, Sun J. Deep residual learning for image recognition. *CVPR* 2016.
