# 01 · ECG Heartbeat Classification on MIT-BIH for TinyML

**Gap:** good arrhythmia classifiers usually need too much compute and memory for a microcontroller.
**Goal:** a heartbeat classifier small enough for a Cortex-M class wearable that still holds up
on *patients it has never seen*.

## What's here

```
ecgtiny/data.py      download MIT-BIH, 0.5–40 Hz band-pass, beat windows, AAMI labels, inter-patient split
ecgtiny/models.py    TinyECGNet (1,965 params) and XGBoost feature extraction
ecgtiny/metrics.py   per-class sensitivity / PPV / F1
train.py             trains + evaluates both models  → results/metrics_{cnn,xgb}.json
export_tinyml.py     int8 per-channel quantization + generated C99 code → results/tinyml/
tests/test_c_model.py  compiles the C with gcc and checks it matches PyTorch
```

## Run it

```bash
pip install -r requirements.txt
python train.py            # downloads ~100 MB from PhysioNet on first run; ~1 min on 4 CPUs
python export_tinyml.py    # quantize + write results/tinyml/ecg_model.[ch]
python tests/test_c_model.py
```

## Method

- **Data:** MIT-BIH Arrhythmia DB, lead MLII. Beats grouped into the 5 AAMI EC57 classes:
  N (normal), S (supraventricular ectopic), V (ventricular ectopic), F (fusion), Q (unknown).
  Paced records 102/104/107/217 excluded.
- **Split:** de Chazal *inter-patient* split, with DS1 (22 records, 51,003 beats) for training and DS2
  (22 different patients, 49,692 beats) for testing. No patient appears in both. Most "99% accuracy" MIT-BIH
  results split beats at random, so the same patient's beats land in train and test; those numbers
  don't carry over to a new wearer.
- **Input per beat:** 0.65 s window around the R-peak, resampled to 128 Hz (83 samples), z-scored, plus:
  - **Patient template channel:** the beat minus that person's median beat. A device can keep this
    as a running median.
  - **5 rhythm-relative RR features:** prematurity vs. the last 10 beats, compensatory pause,
    short-long ratio, and two ratios to the record's mean RR. These are relative, not absolute, so a
    fast or slow resting heart rate doesn't shift them.
- **TinyECGNet:** 3 × Conv1d (2→8→16→16, no BatchNorm) → global average pool → concat RR → 16 → 5.
  ≈49k multiply-accumulates per beat. Trained 30 epochs with Adam, cosine LR, 1/√frequency class weights,
  and amplitude/noise augmentation.
- **XGBoost baseline:** 150 trees, depth 4, using RR features, decimated beat + template difference,
  and 8 morphology statistics.

## Results (DS2, unseen patients)

| Model | Size | Acc | Macro-F1 (N,S,V) | S Se / PPV | V Se / PPV |
|---|---|---|---|---|---|
| TinyECGNet float32, 5 seeds (mean ± std) | 7.9 KB weights | 0.938 ± 0.005 | 0.814 ± 0.018 | 0.66 ± 0.10 / 0.53 ± 0.07 | 0.94 ± 0.01 / 0.85 ± 0.01 |
| TinyECGNet **int8** (seed 0) | **2.4 KB weights** | 0.927 | 0.791 | 0.71 / 0.39 | 0.93 / 0.88 |
| TinyECGNet float32 (seed 0) | 7.9 KB | 0.928 | 0.789 | 0.69 / 0.40 | 0.93 / 0.88 |
| XGBoost (seed 0) | 150 trees | 0.944 | 0.753 | 0.29 / 0.38 | 0.96 / 0.96 |

Full per-class tables: `results/metrics_*.json`.

**Generated C (`results/tinyml/`):** plain C99 with no malloc and no libm. On x86 `gcc -Os` it is 3.8 KB of code+weights
and 9.8 KB of static activation buffers; reusing buffers between layers would cut the RAM roughly in half. It matches PyTorch to
6e-6 on the logits, with identical predictions on 200 test beats. It has not yet been built with
`arm-none-eabi-gcc` or timed on real hardware.

### What improved things (CNN, seed 0, macro-F1 N/S/V)
| Change | Macro-F1 | S sensitivity |
|---|---|---|
| Beat + 4 RR features (2 absolute, 2 relative) | 0.672 | 0.22 |
| + 3 more relative RR features | 0.660 | 0.22 |
| **Patient-template channel + relative-only RR features** | **0.789** | **0.69** |

The big jump came from comparing each beat to the *same person's* normal beat, which the
inter-patient setting rewards.

## Limitations / next steps
- **S is unstable:** sensitivity ranges from 0.53 to 0.80 across seeds. Ensembling or a held-out-record
  validation set for checkpoint selection would make it more stable.
- **F (fusion) is essentially undetected** (F1 ≈ 0.02). DS1 has only 414 F beats, mostly from one record, so
  this is the known weak point of the inter-patient split. Many papers merge F into V.
- R-peaks come from the expert annotations. A device needs its own QRS detector, for example Pan–Tompkins.
- The template is the median over the whole record. On a device it would be a causal running median,
  which still needs evaluating.
- Next: build for Cortex-M4 and measure latency and energy, use full int8 activations (CMSIS-NN),
  try 1-lead wearable data such as the PhysioNet/CinC 2017 AF challenge, and connect to idea 02 (1-lead vs 12-lead).

## References
- Moody & Mark, *The impact of the MIT-BIH Arrhythmia Database*, IEEE EMB Mag. 2001.
- de Chazal, O'Dwyer & Reilly, *Automatic classification of heartbeats using ECG morphology and heartbeat interval features*, IEEE TBME 2004.
- ANSI/AAMI EC57: Testing and reporting performance results of cardiac rhythm and ST segment measurement algorithms.
