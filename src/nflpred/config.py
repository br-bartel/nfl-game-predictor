"""Project paths and constants. Grows as stages need it."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"  # Stage 1: untouched copies of the source data

FIRST_SEASON = 2015  # TODO(you, Stage 1): keep or change, and record why in your decision log.
