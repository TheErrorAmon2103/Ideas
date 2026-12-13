# Is the 1D pseudo-ECG converged in space?

**Run 13 December 2026.** Script: `run_grid_convergence.py`. Raw output:
`outputs/grid_convergence/grid_convergence.json` and `ecg_{sex}.npz`.

## Why it was re-run

README finding 3 called the 1D T wave *fragile*, on the strength of a grid-spacing test comparing
0.02 cm against 0.01 cm (waveform correlation 0.85). That test predated the 5 December I_pCa
correction and was the last analysis in the repo that had not been redone.

It also had a design flaw independent of the correction. **Two spacings can only show that two
answers differ. They cannot show whether the answer is settling.** A correlation of 0.85 between a
coarse and a fine grid is equally consistent with "the fine grid is unreliable" and with "the
coarse grid is too coarse" — opposite conclusions, same number. Three spacings separate them.

A second flaw: the original correlation appears to have been taken over the whole trace. The QRS
is large and robust, so a full-trace correlation can make a badly converged T wave look acceptable.
This re-run reports the ST-T window separately, measured after the latest activation time across
all three runs, since that window is what "T wave" means.

## Setup

Control case only, both sexes. Spacings 0.02, 0.01 (the reference) and 0.005 cm; 300 pre-pacing
beats; `dt` = 0.001 ms; 700 ms recorded. The strand is 1.65 cm, so the three spacings give 82/165/330
cells in men and 74/148/297 in women.

Forward-Euler diffusion is stable while `dt < dx^2 / 2D`. At the finest spacing that bound is
0.005^2 / (2 x 0.00108) = 0.0116 ms, and `dt` = 0.001 ms, so the refinement stays well inside it
and does not re-enter the `dt` trap recorded in finding 2.

## Result

| dx (cm) | cells | QT (ms) | T amplitude (mV) | T area | T peak (ms) | CV (cm/s) | TDR (ms) |
|---|---|---|---|---|---|---|---|
| **Male** | | | | | | | |
| 0.02 | 82 | 291 | -0.00236 | -0.1290 | 204 | 32.8 | 22 |
| 0.01 | 165 | 286 | -0.00187 | -0.0832 | 205 | 37.4 | 20 |
| 0.005 | 330 | 286 | -0.00179 | -0.0742 | 207 | 38.7 | 18 |
| **Female** | | | | | | | |
| 0.02 | 74 | 352 | -0.00153 | -0.0745 | 257 | 24.7 | 23 |
| 0.01 | 148 | 304 | -0.00095 | -0.0289 | 258 | 30.3 | 18 |
| 0.005 | 297 | 299 | -0.00086 | -0.0217 | 258 | 32.0 | 18 |

Pseudo-ECG agreement, ST-T window:

| Comparison | r, male | r, female | relative RMS, male | relative RMS, female |
|---|---|---|---|---|
| 0.02 vs 0.01 cm | 0.9175 | 0.8081 | 0.502 | 1.021 |
| **0.01 vs 0.005 cm** | **0.9994** | **0.9984** | **0.045** | **0.077** |

Against the finest spacing directly: 0.02 cm gives r = 0.9131 (men) and 0.7968 (women), with
relative RMS 0.542 and 1.117.

## Verdict

**Converged.** Refining 0.02 to 0.01 cm changes the ST-T waveform substantially; refining 0.01 to
0.005 cm changes it by 4.5% (men) and 7.7% (women) in RMS, an eleven- to thirteen-fold reduction in
the discrepancy for a halving of the spacing. The reference spacing of 0.01 cm is adequate and the
T wave is **not** fragile to grid spacing. The word was wrong.

The original 0.85 was evidence that **0.02 cm is too coarse**, not that 0.01 cm is unreliable. At
0.02 cm the female QT reads 352 ms against 299 ms at 0.005 cm — inflated by 53 ms — so any older
figure taken from a coarse run should be treated as suspect.

## Two numbers in finding 3 change

* **Male TDR is 18 ms, not 20 ms.** Both sexes read 18 ms at converged spacing, so the
  male-versus-female TDR difference reported in finding 3's table does not survive refinement. With
  `log_interval = 1.0` ms, 18 against 20 was a two-sample difference and was never resolvable;
  it should not have been presented as a sex difference.
* **CV is still drifting at the finest spacing** (male 37.4 to 38.7, female 30.3 to 32.0), so CV
  converges more slowly than the ECG waveform. The internal check still passes: 38.7 / 32.0 = 1.209
  against the 1.225 predicted from the sex-specific diffusivities, 1.3% off.

## What this does and does not change about ECG-level identifiability

The recommendation stands — ECG-level identifiability on a 1D strand should wait for a forward
model with apex-base heterogeneity — but **the reason given in finding 3 was wrong and has been
replaced**. The T wave is numerically sound and physiologically inadequate: converged, and still
tiny and negative, because a 1D transmural strand has no apex-base or chamber heterogeneity from
which to build an upright T wave. That is a limitation of the model, not of the solver, and it is
the stronger argument of the two.

## Checked and ruled out

**Single precision.** PoCL reports `cl_khr_fp64` as unavailable, which would mean the tissue runs
were silently single-precision — material for a convergence study. `chanmap/strand.py:92` requests
`myokit.DOUBLE_PRECISION`, and running the same strand at both precisions gives different
pseudo-ECGs (max difference 4.9e-6 mV), so double precision is genuinely in use. fp64 is core in
OpenCL 3.0 on a CPU device and the extension string is simply not advertised.
