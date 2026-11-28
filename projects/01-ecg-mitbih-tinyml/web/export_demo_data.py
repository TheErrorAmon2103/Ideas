"""Export ECG strips, beats, int8 weights and metrics for the interactive web demo.

    python web/export_demo_data.py    (after train.py and export_tinyml.py)
writes web/demo_data.json, which web/build_demo.py inlines into web/index.html.
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch
from scipy.signal import resample

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ecgtiny.data import CLASSES, DS2, FS, TARGET_FS, load_record  # noqa: E402
from export_tinyml import quantize  # noqa: E402
from ecgtiny.models import TinyECGNet  # noqa: E402

STRIP_S = 12
RECORDS = {  # DS2 test patients; none were seen in training
    100: "Mostly normal sinus rhythm",
    232: "Many S beats; the model misses them because they are this patient's usual rhythm",
    200: "Frequent ventricular (V) beats",
    213: "Fusion (F) and ventricular beats",
    233: "Ventricular bigeminy",
    105: "Noisy recording",
}


def r3(a, d=3):
    return [round(float(v), d) for v in np.ravel(a)]


def main():
    ck = torch.load(ROOT / "results" / "tiny_cnn.pt", weights_only=False)
    model = TinyECGNet()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    mu, sd = ck["rr_mean"], ck["rr_std"]

    layers = {"c1": model.features[0], "c2": model.features[3], "c3": model.features[6],
              "f1": model.head[0], "f2": model.head[2]}
    weights = {}
    for name, layer in layers.items():
        q, s = quantize(layer.weight.detach().numpy())
        weights[name] = {"w": q.ravel().tolist(), "s": r3(s, 9), "b": r3(layer.bias.detach().numpy(), 9),
                         "shape": list(q.shape)}
        # make the reference model compute exactly what the int8 page computes
        layer.weight.data = torch.from_numpy(q.astype(np.float32) * s.reshape(-1, *[1] * (q.ndim - 1)))
    weights["rr_mean"], weights["rr_std"] = r3(mu, 9), r3(sd, 9)

    records = []
    for rec, desc in RECORDS.items():
        assert rec in DS2
        X, F, y, pos, sig = load_record(rec, ROOT / "data" / "mitdb", return_pos=True)
        with torch.no_grad():
            logits = model(torch.from_numpy(X), torch.from_numpy((F - mu) / sd)).numpy()
        pred = logits.argmax(1)
        # choose the 12 s window with the most non-normal beats (ties -> earliest)
        win = STRIP_S * FS
        starts = np.arange(0, len(sig) - win, FS)
        score = [((pos >= a) & (pos < a + win - FS) & (y != 0)).sum() for a in starts]
        a = int(starts[int(np.argmax(score))])
        idx = np.where((pos >= a + int(0.3 * FS)) & (pos < a + win - int(0.45 * FS)))[0]
        strip = resample(sig[a: a + win], STRIP_S * TARGET_FS)
        cm = np.zeros((5, 5), int)
        np.add.at(cm, (y, pred), 1)
        records.append({
            "id": rec, "desc": desc, "fs": TARGET_FS, "strip": r3(strip),
            "template": r3(np.median(X[:, 0], 0)),
            "n_beats": int(len(y)), "acc": round(float((pred == y).mean()), 4),
            "confusion": cm.tolist(),
            "beats": [{
                "t": round((pos[i] - a) / FS, 3), "y": int(y[i]), "x": r3(X[i, 0]),
                "rr": r3(F[i], 4), "ref": r3(logits[i], 4),
            } for i in idx],
        })
        print(rec, len(idx), "beats in strip; classes", np.bincount(y[idx], minlength=5))

    metrics = {k: json.loads((ROOT / "results" / f"metrics_{k}.json").read_text())
               for k in ["cnn", "cnn_int8", "xgb"]}
    out = {"classes": CLASSES, "weights": weights, "records": records, "metrics": metrics}
    p = ROOT / "web" / "demo_data.json"
    p.write_text(json.dumps(out, separators=(",", ":")))
    print(f"wrote {p} ({p.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
