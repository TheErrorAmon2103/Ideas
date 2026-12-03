#!/usr/bin/env bash
# Create a virtual environment and install the dependencies.
#   ./setup.sh          -> default PyTorch wheel from PyPI (CUDA build on Linux)
#   ./setup.sh --cpu    -> smaller CPU-only PyTorch wheel
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
"$PYTHON" -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip

if [[ "${1:-}" == "--cpu" ]]; then
    pip install torch --index-url https://download.pytorch.org/whl/cpu
fi
pip install -r requirements.txt

python - <<'PY'
from importlib.metadata import version
import biosppy, torch, wfdb  # noqa: F401  (import check)
print(f"wfdb {version('wfdb')} | biosppy {version('biosppy')} | torch {version('torch')} "
      f"(CUDA available: {torch.cuda.is_available()})")
PY
echo "Done. Activate the environment with: source .venv/bin/activate"
