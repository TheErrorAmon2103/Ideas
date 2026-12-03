#!/usr/bin/env bash
# System libraries + Python environment for the simulations (Debian/Ubuntu).
#   SUNDIALS (CVODES) for single-cell runs; an OpenCL runtime for tissue runs.
#   PoCL gives a CPU OpenCL device when there is no GPU.
set -euo pipefail
cd "$(dirname "$0")"
if command -v apt-get >/dev/null; then
    sudo apt-get install -y libsundials-dev ocl-icd-opencl-dev opencl-headers pocl-opencl-icd
fi
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m myokit system | grep -E "Sundials|OpenCL"
.venv/bin/python -m myokit opencl | grep -E "Name" | head -2
