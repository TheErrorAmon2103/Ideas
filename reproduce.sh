#!/usr/bin/env bash
# Every simulation in this repo, in dependency order.
#
# Timings are what was measured on 4 CPU cores (Xeon 2.10 GHz, PoCL on CPU);
# a machine with a real GPU will be much faster on the tissue runs and about
# the same on the single-cell ones, which are CVODES on one core.
#
#   ./reproduce.sh          everything, about 3.5 hours
#   ./reproduce.sh fast     everything except the tissue runs, about 1.3 hours
#   ./reproduce.sh figures  no simulation; rebuild figures from committed JSON
#
# Outputs land in outputs/ (gitignored). The small curated copies in results/
# are what the docs cite; copy from outputs/ deliberately rather than
# automatically, so a bad run cannot overwrite a good committed result.
set -euo pipefail
cd "$(dirname "$0")"
PY=.venv/bin/python
MODE="${1:-all}"

if [ ! -x "$PY" ]; then
    echo "No .venv - run ./setup.sh first." >&2
    exit 1
fi

step() {
    printf '\n=== %s\n' "$1"
    shift
    local t0=$SECONDS
    "$@"
    printf '    (%d s)\n' "$((SECONDS - t0))"
}

if [ "$MODE" = "figures" ]; then
    step "gamma against rate (no simulation)" $PY plot_separability.py
    echo; echo "Figures rebuilt."
    exit 0
fi

step "single-cell APs, every sex x layer                 (~1 min)" \
     $PY run_single_cell.py
step "cell-level identifiability, 13 conductances        (~6 min)" \
     $PY run_cell_identifiability.py
step "step-size robustness, 5%                           (~6 min)" \
     $PY run_cell_identifiability.py --step 0.05
step "step-size robustness, 20%                          (~6 min)" \
     $PY run_cell_identifiability.py --step 0.20
step "multi-rate identifiability, 4 rates x 2 sexes      (~28 min)" \
     $PY run_multirate_identifiability.py --cls 2000 1000 600 400
step "mexiletine challenge, 3 doses x 2 sexes            (~31 min)" \
     $PY run_drug_challenge.py
step "I_Ks gating and sensitivity shape                  (~15 min)" \
     $PY run_iks_gating.py
step "loss decomposition (no simulation)" $PY analyse_loss.py
step "LQT pairwise identifiability (no simulation)" $PY analyse_lqt.py
step "gamma against rate figure (no simulation)" $PY plot_separability.py

if [ "$MODE" = "fast" ]; then
    echo; echo "Done (fast mode: tissue runs skipped)."
    exit 0
fi

step "transmural strand, 2 sexes x control/LQT1/LQT2/LQT3 (~42 min)" \
     $PY run_strand.py
step "multi-beat LQT2 tissue runs                         (~25 min)" \
     $PY run_multibeat.py
step "grid convergence, 3 spacings x 2 sexes              (~40 min)" \
     $PY run_grid_convergence.py

echo
echo "Done. Regression guards:  .venv/bin/python -m pytest tests/ -q --runslow"
