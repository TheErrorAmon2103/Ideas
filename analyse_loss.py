#!/usr/bin/env python
"""Split each conductance's identifiability loss into its two causes.

crlb_sd_log_alone is the Cramer-Rao SD if every *other* parameter were known
exactly. crlb_sd_log is the SD when all 12 are estimated jointly. So:

  alone   = how much the waveform moves when this parameter alone changes
            (large  -> the observable barely sees it: INSENSITIVE)
  joint/alone = the price of not knowing the others
            (large  -> other parameters compensate for it: CONFOUNDED)

The distinction decides the fix. A confounded parameter is fixed by changing
the experiment (varied pacing, multiple drug conditions, re-parameterisation).
An insensitive parameter is not fixable that way at all -- it needs a
different observable.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
d = json.loads((ROOT / "results" / "cell_identifiability.json").read_text())

rows = []
for p in d["male"]["params"]:
    m, f = d["male"]["params"][p], d["female"]["params"][p]
    rows.append((m["crlb_sd_log"] / m["crlb_sd_log_alone"], p, m, f))

hdr = f'{"param":7s} {"alone(M)":>9s} {"joint(M)":>9s} {"loss":>6s} | {"alone(F)":>9s} {"joint(F)":>9s} {"loss":>6s}'
print(hdr)
print("-" * len(hdr))
for _, p, m, f in sorted(rows, reverse=True):
    rm = m["crlb_sd_log"] / m["crlb_sd_log_alone"]
    rf = f["crlb_sd_log"] / f["crlb_sd_log_alone"]
    print(f'{p:7s} {m["crlb_sd_log_alone"]:9.4f} {m["crlb_sd_log"]:9.4f} {rm:5.1f}x '
          f'| {f["crlb_sd_log_alone"]:9.4f} {f["crlb_sd_log"]:9.4f} {rf:5.1f}x')
