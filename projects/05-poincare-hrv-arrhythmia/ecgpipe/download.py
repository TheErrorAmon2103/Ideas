"""Download MIT-BIH records from PhysioNet and load them with wfdb."""
from pathlib import Path

import numpy as np
import wfdb

from .config import DATA_DIR, DATABASE


def _is_complete(data_dir: Path, record: str) -> bool:
    return all((data_dir / f"{record}.{ext}").exists() for ext in ("hea", "dat", "atr"))


def download_records(records, data_dir: Path = DATA_DIR, database: str = DATABASE,
                     overwrite: bool = False):
    """Fetch the signal (.dat/.hea) and reference annotations (.atr) for each record.

    Records that are already on disk are skipped unless ``overwrite`` is set.
    """
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    missing = [r for r in records if overwrite or not _is_complete(data_dir, r)]
    if missing:
        print(f"Downloading {database} records {missing} -> {data_dir}")
        wfdb.dl_database(database, dl_dir=str(data_dir), records=missing,
                         annotators=["atr"], overwrite=overwrite)
    else:
        print(f"All records already present in {data_dir}")
    for r in records:
        if not _is_complete(data_dir, r):
            raise FileNotFoundError(f"Record {r} is incomplete in {data_dir}")


def load_record(record: str, data_dir: Path = DATA_DIR, channel: int = 0):
    """Return (signal in mV, sampling rate, reference annotation, lead name)."""
    path = str(Path(data_dir) / record)
    rec = wfdb.rdrecord(path, channels=[channel])
    ann = wfdb.rdann(path, "atr")
    signal = rec.p_signal[:, 0].astype(np.float64)
    return signal, float(rec.fs), ann, rec.sig_name[0]
