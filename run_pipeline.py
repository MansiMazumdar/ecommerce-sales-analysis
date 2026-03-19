"""
run_pipeline.py
Entry point to execute the full pipeline:
  1. Generate synthetic raw data
  2. Clean the data
  3. Run analysis and produce reports

Usage:
    python run_pipeline.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from generate_data import main as generate
from data_cleaning  import clean_pipeline
from analysis       import run_analysis


def main():
    print("\n" + "=" * 55)
    print("  FULL E-COMMERCE SALES PIPELINE")
    print("=" * 55)

    print("\n▶  1/3  Generating raw data …")
    generate()

    print("\n▶  2/3  Cleaning data …")
    clean_pipeline()

    print("\n▶  3/3  Running analysis …")
    run_analysis()

    print("\nAll done! Check the reports/ directory for charts and summaries.\n")


if __name__ == "__main__":
    main()
