"""
run_pipeline.py — Full pipeline entry point
Usage: python src/run_pipeline.py   OR   python run_pipeline.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from data_cleaning import clean_pipeline
from analysis      import run_analysis

def main():
    print("\n" + "=" * 60)
    print("  OLIST E-COMMERCE FULL PIPELINE")
    print("=" * 60)
    print("\n▶  1/2  Cleaning & merging data …")
    clean_pipeline()
    print("\n▶  2/2  Running analysis …")
    run_analysis()
    print("\nDone! Check reports/ for charts and summaries.\n")

if __name__ == "__main__":
    main()
