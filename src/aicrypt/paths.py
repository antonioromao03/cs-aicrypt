"""Repository paths, so notebooks save exhibits to the same place wherever they run."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
FIGURES = ROOT / "figures"
MODELS = ROOT / "models"
