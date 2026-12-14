# What is in `results/`

Small curated outputs that the docs cite. Simulations write to `outputs/`, which is
gitignored; files are copied here deliberately so that a bad run cannot overwrite a good
committed result.

| File | Produced by | Cited in |
|---|---|---|
| `action_potentials_control.png`, `apd_control.json` | `run_single_cell.py` | README finding 1 |
| `cell_identifiability.json`, `cell_identifiability.png` | `run_cell_identifiability.py` | README findings 4, 4b, 4c |
| `step_check/step_0.05.json`, `step_check/step_0.20.json` | `run_cell_identifiability.py --step 0.05 / 0.20` | [`step-robustness.md`](../docs/step-robustness.md) |
| `strand/markers.json`, `strand/pseudo_ecg_sex_disease.png` | `run_strand.py` | README findings 3, 3b |
| `multibeat/*.json`, `multibeat/multibeat_LQT2.png` | `run_multibeat.py` | README finding 5 |
| `grid_convergence/grid_convergence.json` | `run_grid_convergence.py` | [`grid-convergence.md`](../docs/grid-convergence.md) |
| `multirate/multirate_4rate.json` | `run_multirate_identifiability.py --cls 2000 1000 600 400` | [`separability.md`](../docs/separability.md) |
| `multirate/multirate_male_2000_1000_600.json` | same, `--sexes male --cls 2000 1000 600` | [`separability.md`](../docs/separability.md) — the clean male stack |
| `multirate/gamma_vs_rate.png` | `plot_separability.py` | [`separability.md`](../docs/separability.md) |
| `drug_challenge/drug_challenge.json` | `run_drug_challenge.py` | [`separability.md`](../docs/separability.md) |
| `sex_tables/cell_identifiability_peirlinck_2layer.json` | `run_cell_identifiability.py --table peirlinck --layers endo epi` | [`sex-tables.md`](../docs/sex-tables.md) — the like-for-like control |
| `sex_tables/cell_identifiability_yangclancy.json` | `run_cell_identifiability.py --table yang_clancy` | [`sex-tables.md`](../docs/sex-tables.md) — the Yang & Clancy variant |
| `sex_tables/layers/layer_{endo,mid,epi}.json` | `run_cell_identifiability.py --layers <layer>` | [`sex-tables.md`](../docs/sex-tables.md) sec. 8 |
| `sex_tables/icaL_layer.json` | scratch script reproduced in [`sex-tables.md`](../docs/sex-tables.md) sec. 5 | the cost of the missing I_CaL layer factor |
| `iks_gating/iks_gating.json`, `iks_gating.png` | `run_iks_gating.py` | [`separability.md`](../docs/separability.md) — the refuted hypothesis |

## Files kept although they are wrong

Two runs are retained because a withdrawal should be checkable, not invisible. Neither is
cited as a result.

| File | What is wrong with it |
|---|---|
| `multirate/multirate_1000_500_350_REJECTED_350.json` | The 350 ms block alternates (12.1 ms in the male mid cell, 2.5 ms in the female). Its 500 ms and 1000 ms blocks are fine and are the source of the 500 ms row in `separability.md`. |
| `multirate/multirate_4rate.json` | The **male** 400 ms block fails the phase test (even/odd sensitivity r = 0.38 for I_Ks, −0.72 for late I_Na), so the male 400 ms and male stacked figures in this file are artefacts. Every female block, and every male block from 2000 to 600 ms, is sound. |

The current code would reject both: `run_multirate_identifiability.py` runs the even/odd
phase test before simulating a rate and refuses any cycle length that fails it.
