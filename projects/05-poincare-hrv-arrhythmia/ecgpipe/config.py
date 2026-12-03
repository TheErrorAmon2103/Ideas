"""Shared paths and label definitions."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "mitdb"
OUTPUT_DIR = ROOT / "outputs"
MODEL_DIR = ROOT / "models"

DATABASE = "mitdb"          # MIT-BIH Arrhythmia Database on PhysioNet
DEFAULT_RECORDS = ["208"]   # 208 has plenty of normal, PVC and fusion beats

# MIT-BIH beat symbols -> AAMI EC57 classes.
#   N: normal / bundle branch block   S: supraventricular ectopic
#   V: ventricular ectopic            F: fusion   Q: paced / unclassifiable
AAMI_MAP = {
    "N": "N", "L": "N", "R": "N", "e": "N", "j": "N",
    "A": "S", "a": "S", "J": "S", "S": "S",
    "V": "V", "E": "V",
    "F": "F",
    "/": "Q", "f": "Q", "Q": "Q",
}
AAMI_CLASSES = ["N", "S", "V", "F", "Q"]
AAMI_NAMES = {
    "N": "Normal",
    "S": "Supraventricular ectopic",
    "V": "Ventricular ectopic",
    "F": "Fusion",
    "Q": "Paced / unknown",
}
