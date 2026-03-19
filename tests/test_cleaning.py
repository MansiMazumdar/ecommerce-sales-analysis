"""
Unit tests for data_cleaning.py
Run: python -m unittest discover tests/ -v
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import unittest
import numpy as np
import pandas as pd


def make_orders():
    return pd.DataFrame({
        "order_id"                    : ["O1","O2","O3"],
        "customer_id"                 : ["C1","C2","C3"],
        "order_status"                : ["delivered","delivered","canceled"],
        "order_purchase_timestamp"    : ["2018-01-10 10:00:00","2018-02-15 12:00:00","2018-03-01 09:00:00"],
        "order_approved_at"           : ["2018-01-10 11:00:00","2018-02-15 13:00:00","2018-03-01 10:00:00"],
        "order_delivered_carrier_date": ["2018-01-12 00:00:00","2018-02-18 00:00:00","2018-03-05 00:00:00"],
        "order_delivered_customer_date":["2018-01-15 00:00:00","2018-02-22 00:00:00","2018-03-10 00:00:00"],
        "order_estimated_delivery_date":["2018-01-20 00:00:00","2018-02-20 00:00:00","2018-03-15 00:00:00"],
    })

def make_items():
    return pd.DataFrame({
        "order_id"          : ["O1","O1","O2"],
        "order_item_id"     : [1,2,1],
        "product_id"        : ["P1","P2","P3"],
        "seller_id"         : ["S1","S1","S2"],
        "shipping_limit_date":["2018-01-12","2018-01-12","2018-02-18"],
        "price"             : [100.0, 50.0, 200.0],
        "freight_value"     : [10.0, 5.0, 20.0],
    })

def make_products():
    return pd.DataFrame({
        "product_id"              : ["P1","P2","P3"],
        "product_category_name"   : ["beleza_saude","informatica_acessorios", None],
        "product_name_lenght"     : [40, 30, 20],
        "product_description_lenght": [200,150,100],
        "product_photos_qty"      : [3,2,1],
        "product_weight_g"        : [300,500,200],
        "product_length_cm"       : [20,30,15],
        "product_height_cm"       : [10,15,8],
        "product_width_cm"        : [15,20,10],
    })

def make_cat_trans():
    return pd.DataFrame({
        "product_category_name"        : ["beleza_saude","informatica_acessorios"],
        "product_category_name_english": ["health_beauty","computers_accessories"],
    })


class TestTranslateCategories(unittest.TestCase):
    def test_translation_applied(self):
        from data_cleaning import translate_categories
        products  = make_products()
        cat_trans = make_cat_trans()
        result    = translate_categories(products, cat_trans)
        self.assertIn("category", result.columns)
        self.assertEqual(result.loc[result["product_id"]=="P1","category"].values[0],
                         "health_beauty")

    def test_missing_category_filled(self):
        from data_cleaning import translate_categories
        products  = make_products()
        cat_trans = make_cat_trans()
        result    = translate_categories(products, cat_trans)
        self.assertFalse(result["category"].isnull().any())


class TestFilterOrders(unittest.TestCase):
    def test_only_delivered_kept(self):
        from data_cleaning import filter_orders
        df = make_orders()
        df["revenue"] = [150.0, 200.0, 100.0]
        result = filter_orders(df)
        self.assertEqual(len(result), 2)
        self.assertTrue((result["order_status"] == "delivered").all())


class TestFeatureEngineering(unittest.TestCase):
    def _make_clean_df(self):
        from data_cleaning import filter_orders, feature_engineering
        df = make_orders()
        df["revenue"]       = [150.0, 200.0, 100.0]
        df["freight"]       = [15.0,  20.0,  10.0]
        df["review_score"]  = [4.5,   3.0,   5.0]
        df["early_delivery"]= [1,     0,     1]
        df = filter_orders(df)
        return feature_engineering(df)

    def test_new_columns_exist(self):
        df = self._make_clean_df()
        for col in ["year","month","quarter","delivery_days","early_delivery","total_order_value"]:
            self.assertIn(col, df.columns)

    def test_delivery_days_positive(self):
        df = self._make_clean_df()
        self.assertTrue((df["delivery_days"] >= 0).all())

    def test_total_order_value(self):
        df = self._make_clean_df()
        expected = np.round(df["revenue"] + df["freight"], 2)
        pd.testing.assert_series_equal(df["total_order_value"], expected, check_names=False)


if __name__ == "__main__":
    unittest.main()
