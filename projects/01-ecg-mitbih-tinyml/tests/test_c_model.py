"""Compile the generated C model with the host compiler and check it matches PyTorch.

    python tests/test_c_model.py      (run export_tinyml.py first)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

T = Path(__file__).resolve().parents[1] / "results" / "tinyml"

HARNESS = r"""
#include <stdio.h>
#include "ecg_model.h"
int main(void) {
    float beat[ECG_BEAT_LEN], tmpl[ECG_BEAT_LEN], rr[ECG_N_RR], lg[ECG_N_CLASSES];
    for (;;) {
        for (int i = 0; i < ECG_BEAT_LEN; i++) if (scanf("%f", &beat[i]) != 1) return 0;
        for (int i = 0; i < ECG_BEAT_LEN; i++) if (scanf("%f", &tmpl[i]) != 1) return 1;
        for (int i = 0; i < ECG_N_RR; i++) if (scanf("%f", &rr[i]) != 1) return 1;
        int c = ecg_classify(beat, tmpl, rr, lg);
        printf("%d", c);
        for (int i = 0; i < ECG_N_CLASSES; i++) printf(" %.6f", lg[i]);
        printf("\n");
    }
}
"""


def main() -> int:
    g = np.load(T / "golden.npz")
    X, F, ref = g["X"], g["F"], g["logits"]
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "main.c").write_text(HARNESS)
        exe = Path(d) / "ecg"
        subprocess.run(["gcc", "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-I", str(T),
                        str(Path(d) / "main.c"), str(T / "ecg_model.c"), "-o", str(exe)], check=True)
        lines = []
        for x, f in zip(X, F):
            tmpl = x[0] - x[1]
            lines.append(" ".join(f"{v:.9g}" for v in np.concatenate([x[0], tmpl, f])))
        out = subprocess.run([str(exe)], input="\n".join(lines), capture_output=True,
                             text=True, check=True).stdout.split("\n")
    got = np.array([[float(v) for v in l.split()[1:]] for l in out if l])
    err = np.abs(got - ref).max()
    agree = (got.argmax(1) == ref.argmax(1)).mean()
    print(f"{len(got)} beats: max |logit diff| = {err:.2e}, class agreement = {agree:.3f}")
    return 0 if err < 1e-3 and agree == 1.0 else 1


if __name__ == "__main__":
    sys.exit(main())
