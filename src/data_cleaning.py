"""
data_cleaning.py
----------------
Cleans raw e-commerce sales data using Pandas and NumPy.

Steps
-----
1. Load raw CSV
2. Remove duplicate records
3. Standardise inconsistent category & region labels
4. Parse mixed-format dates to a single ISO format
5. Handle missing values (numerical → median; categorical → mode)
6. Feature transformations (profit_after_discount, month, quarter)
7. Save cleaned dataset
"""

import numpy as np
import pandas as pd
from pathlib import Path


# ── paths ──────────────────────────────────────────────────────────────────────
RAW_PATH     = Path("data/raw_sales.csv")
CLEANED_PATH = Path("data/cleaned_sales.csv")


# ── category & region maps ─────────────────────────────────────────────────────
CATEGORY_MAP = {
    "electronics": "Electronics", "electronicss": "Electronics",
    "clothing": "Clothing", "cloth": "Clothing",
    "books": "Books",
    "home & kitchen": "Home & Kitchen",
    "sports": "Sports",
}

REGION_MAP = {
    "north": "North", "norht": "North",
    "south": "South",
    "east": "East", "est": "East",
    "west": "West",
}


def load_raw(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"[load]       {len(df):,} rows, {df.shape[1]} columns")
    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()
    print(f"[duplicates] removed {before - len(df):,} duplicate rows → {len(df):,} remain")
    return df


def standardise_categories(df: pd.DataFrame) -> pd.DataFrame:
    df["category"] = (
        df["category"]
        .str.strip()
        .str.lower()
        .map(lambda x: CATEGORY_MAP.get(x, x.title()) if pd.notna(x) else x)
    )
    df["region"] = (
        df["region"]
        .str.strip()
        .str.lower()
        .map(lambda x: REGION_MAP.get(x, x.title()) if pd.notna(x) else x)
    )
    print("[categories] category & region labels standardised")
    return df


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    df["date"] = pd.to_datetime(df["date"], format="mixed", dayfirst=False)
    print(f"[dates]      parsed; range {df['date'].min().date()} → {df['date'].max().date()}")
    return df


def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    missing_before = df.isnull().sum().sum()

    # numerical: fill with column median
    num_cols = ["quantity", "unit_price", "revenue"]
    for col in num_cols:
        median = df[col].median()
        df[col] = df[col].fillna(median)

    # categorical: fill with column mode
    cat_cols = ["category", "region"]
    for col in cat_cols:
        mode = df[col].mode()[0]
        df[col] = df[col].fillna(mode)

    missing_after = df.isnull().sum().sum()
    print(f"[missing]    {missing_before:,} → {missing_after:,} null values")
    return df


def feature_engineering(df: pd.DataFrame) -> pd.DataFrame:
    df["profit_after_discount"] = np.round(
        df["revenue"] * (1 - df["discount_pct"]), 2
    )
    df["month"]   = df["date"].dt.month
    df["quarter"] = df["date"].dt.quarter
    df["year"]    = df["date"].dt.year
    print("[features]   added profit_after_discount, month, quarter, year")
    return df


def save_cleaned(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"[save]       cleaned data written to {path}  ({len(df):,} rows)")


def clean_pipeline() -> pd.DataFrame:
    print("=" * 55)
    print("  E-Commerce Data Cleaning Pipeline")
    print("=" * 55)
    df = load_raw(RAW_PATH)
    df = remove_duplicates(df)
    df = standardise_categories(df)
    df = parse_dates(df)
    df = handle_missing(df)
    df = feature_engineering(df)
    save_cleaned(df, CLEANED_PATH)
    print("=" * 55)
    print("  Pipeline complete ✓")
    print("=" * 55)
    return df


if __name__ == "__main__":
    clean_pipeline()
