# Task spec: ECG drug-trial data pipeline

Self-contained data engineering task. No cardiac background needed — everything you need is below.

## Background

A clinical trial gave healthy volunteers several drugs that affect the heart's electrical
recovery, and recorded ECGs at many timepoints. The data is public. I need it turned into one
clean table so I can analyse it.

## The data

**ECGRDVQ**, on PhysioNet: https://physionet.org/content/ecgrdvq/1.0.0/

- 22 healthy volunteers
- 5 study periods per person, one week apart, randomised and double-blind
- Each period is one of: **dofetilide** 500 µg · **quinidine sulfate** 400 mg ·
  **ranolazine** 1500 mg · **verapamil HCl** 120 mg · **placebo**
- 16 timepoints per period, before and after the dose
- ~5,232 twelve-lead ECGs total, 1000 Hz
- The dataset also ships median beats and annotation files — look at what's there before
  deciding what to parse. Using what is provided is better than recomputing it.

## What I need

**One table (CSV or Parquet), one row per ECG recording**, with:

| Column | Notes |
|---|---|
| `subject_id` | |
| `period` | which of the 5 |
| `drug` | one of the five above |
| `timepoint` | hours relative to dose, negative for pre-dose |
| `plasma_conc` | drug concentration if present in the dataset |
| `heart_rate_bpm` | |
| `rr_ms` | |
| `qt_ms` | |
| `qtcf_ms` | QT corrected for heart rate, Fridericia: QT / (RR in seconds)^(1/3) |
| `qrs_ms` | |
| `pr_ms` | |
| `jt_peak_ms` | from the end of the QRS to the peak of the T wave |
| `t_peak_t_end_ms` | from the peak of the T wave to its end |
| `t_amplitude_mv` | |
| plus any subject-level fields the dataset provides (age, sex, etc.) | |

Plus a **second, smaller table**: one row per subject per drug, giving the change from that
subject's own pre-dose baseline at the timepoint where the drug effect is largest.

## How to decide the measurement details

I have deliberately not specified which ECG lead to measure from, how to handle beats the
annotations mark as bad, or what to do when a recording is missing. **Make a reasonable choice,
write down what you chose and why, and tell me.** If something seems ambiguous enough that the
answer would change my results, ask me before you build it.

## What done looks like

1. The table, as above.
2. The code that produced it, runnable by me from a clean checkout with one command.
3. A short README: what you chose and why, what you had to work around, what you'd do differently.
4. **A list of the problems you found in the data** — missing recordings, subjects who dropped
   out, timepoints that don't exist, anything that looked wrong. This matters as much as the table.

## What I care about

- That I can re-run it and get the same numbers.
- That you tell me what you were unsure about, rather than quietly picking something.
- That the "problems found" list is honest. Real clinical data is messy; a pipeline that reports
  no problems has usually hidden them.

Speed is not a criterion. This runs once.

## Scale

A few days of evening work, not a project. If it's ballooning, stop and tell me — that means I
specified it badly.
