"""Paths and download locations."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"

# O'Hara-Rudy 2011 human ventricular model (endocardial variant), curated CellML from
# the Chaste project. Downloaded on first use rather than committed.
ORD_URL = "https://raw.githubusercontent.com/Chaste/cellml/master/cellml/ohara_rudy_2011_endo.cellml"
ORD_PATH = DATA_DIR / "ohara_rudy_2011_endo.cellml"
