"""
Unit tests for data_cleaning.py
Run: pytest tests/   or   python -m pytest tests/
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import numpy as np
import pandas as pd
import unittest

from data_cleaning import (
    remove_duplicates,
    standardise_categories,
    handle_missing,
    feature_engineering,
)


def make_df():
    return pd.DataFrame({
        "order_id"    : ["A", "B", "C", "C"],
        "date"        : pd.to_datetime(["2023-01-01"] * 4),
        "category"    : ["Electronics", "clothing", "BOOKS", "BOOKS"],
        "region"      : ["North", "south", "EAST", "EAST"],
        "quantity"    : [2, None, 3, 3],
        "unit_price"  : [100.0, 50.0, None, None],
        "revenue"     : [200.0, 150.0, 90.0, 90.0],
        "customer_id" : ["C1", "C2", "C3", "C3"],
        "product_id"  : ["P1", "P2", "P3", "P3"],
        "discount_pct": [0.10, 0.05, 0.20, 0.20],
    })


class TestRemoveDuplicates(unittest.TestCase):
    def test_removes_exact_duplicates(self):
        df = make_df()
        result = remove_duplicates(df)
        self.assertEqual(len(result), 3)


class TestStandardiseCategories(unittest.TestCase):
    def test_category_labels(self):
        df = remove_duplicates(make_df())
        df = standardise_categories(df)
        valid = {"Electronics", "Clothing", "Books", "Home & Kitchen", "Sports"}
        self.assertTrue(set(df["category"].dropna()).issubset(valid))

    def test_region_labels(self):
        df = remove_duplicates(make_df())
        df = standardise_categories(df)
        valid = {"North", "South", "East", "West"}
        self.assertTrue(set(df["region"].dropna()).issubset(valid))


class TestHandleMissing(unittest.TestCase):
    def test_no_nulls_after_fill(self):
        df = remove_duplicates(make_df())
        df = standardise_categories(df)
        df = handle_missing(df)
        cols = ["quantity", "unit_price", "revenue", "category", "region"]
        self.assertEqual(df[cols].isnull().sum().sum(), 0)


class TestFeatureEngineering(unittest.TestCase):
    def _clean(self):
        df = remove_duplicates(make_df())
        df = standardise_categories(df)
        df = handle_missing(df)
        return feature_engineering(df)

    def test_new_columns_exist(self):
        df = self._clean()
        for col in ["profit_after_discount", "month", "quarter", "year"]:
            self.assertIn(col, df.columns)

    def test_profit_formula(self):
        df = self._clean()
        expected = np.round(df["revenue"] * (1 - df["discount_pct"]), 2)
        pd.testing.assert_series_equal(
            df["profit_after_discount"], expected, check_names=False
        )

    def test_month_range(self):
        df = self._clean()
        self.assertTrue(df["month"].between(1, 12).all())

    def test_quarter_range(self):
        df = self._clean()
        self.assertTrue(df["quarter"].between(1, 4).all())


if __name__ == "__main__":
    unittest.main()
