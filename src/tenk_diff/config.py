"""Shared paths and settings."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

# Item 1A became required for fiscal years ending after December 1, 2005
SINCE = "2006-01-01"

# Sections shorter than this are bad cuts or "Not applicable", not real Risk Factors
MIN_WORDS = 300