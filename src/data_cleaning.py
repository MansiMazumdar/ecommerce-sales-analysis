"""
data_cleaning.py
----------------
Cleans and merges the 8 Olist Brazilian E-Commerce tables into one
analysis-ready master DataFrame.

Steps
-----
1. Load all raw CSVs
2. Inspect missing values and duplicates
3. Merge tables on shared keys
4. Translate Portuguese category names to English
5. Filter out non-delivered / cancelled orders
6. Handle missing values
7. Parse timestamps → extract date features
8. Engineer new features (revenue, delivery days, etc.)
9. Save master cleaned CSV
"""

import numpy as np
import pandas as pd
from pathlib import Path

RAW_DIR     = Path("data/raw")
CLEANED_DIR = Path("data/cleaned")
CLEANED_DIR.mkdir(parents=True, exist_ok=True)
MASTER_PATH = CLEANED_DIR / "olist_master.csv"


# ── 1. Load ────────────────────────────────────────────────────────────────────
def load_raw():
    print("=" * 60)
    print("  Olist Data Cleaning Pipeline")
    print("=" * 60)

    orders    = pd.read_csv(RAW_DIR / "olist_orders_dataset.csv")
    items     = pd.read_csv(RAW_DIR / "olist_order_items_dataset.csv")
    payments  = pd.read_csv(RAW_DIR / "olist_order_payments_dataset.csv")
    reviews   = pd.read_csv(RAW_DIR / "olist_order_reviews_dataset.csv")
    products  = pd.read_csv(RAW_DIR / "olist_products_dataset.csv")
    customers = pd.read_csv(RAW_DIR / "olist_customers_dataset.csv")
    sellers   = pd.read_csv(RAW_DIR / "olist_sellers_dataset.csv")
    cat_trans = pd.read_csv(RAW_DIR / "product_category_name_translation.csv")

    print(f"[load] orders={len(orders):,}  items={len(items):,}  "
          f"payments={len(payments):,}  reviews={len(reviews):,}")
    print(f"[load] products={len(products):,}  customers={len(customers):,}  "
          f"sellers={len(sellers):,}  categories={len(cat_trans)}")

    return orders, items, payments, reviews, products, customers, sellers, cat_trans


# ── 2. Translate categories ────────────────────────────────────────────────────
def translate_categories(products, cat_trans):
    # clean BOM from translation file
    cat_trans.columns = cat_trans.columns.str.replace('\ufeff', '', regex=False).str.strip()
    products = products.merge(cat_trans, on="product_category_name", how="left")
    # fill untranslated with cleaned Portuguese name
    products["category"] = products["product_category_name_english"].fillna(
        products["product_category_name"].str.replace("_", " ").str.title()
    ).fillna("Unknown")
    print(f"[categories] {products['category'].nunique()} unique categories after translation")
    return products


# ── 3. Aggregate payments per order ───────────────────────────────────────────
def aggregate_payments(payments):
    pay_agg = payments.groupby("order_id").agg(
        payment_value      = ("payment_value", "sum"),
        payment_type       = ("payment_type",  lambda x: x.mode()[0]),
        payment_installments = ("payment_installments", "max"),
    ).reset_index()
    return pay_agg


# ── 4. Aggregate reviews per order ────────────────────────────────────────────
def aggregate_reviews(reviews):
    rev_agg = reviews.groupby("order_id").agg(
        review_score = ("review_score", "mean")
    ).reset_index()
    rev_agg["review_score"] = rev_agg["review_score"].round(1)
    return rev_agg


# ── 5. Merge all tables ────────────────────────────────────────────────────────
def merge_tables(orders, items, payments, reviews, products, customers, sellers, cat_trans):
    products = translate_categories(products, cat_trans)
    pay_agg  = aggregate_payments(payments)
    rev_agg  = aggregate_reviews(reviews)

    # items + product info
    items = items.merge(
        products[["product_id", "category", "product_weight_g"]],
        on="product_id", how="left"
    )
    # items + seller state
    items = items.merge(
        sellers[["seller_id", "seller_state"]],
        on="seller_id", how="left"
    )
    # aggregate items per order
    items_agg = items.groupby("order_id").agg(
        revenue        = ("price",            "sum"),
        freight        = ("freight_value",    "sum"),
        item_count     = ("order_item_id",    "max"),
        category       = ("category",         lambda x: x.mode()[0] if x.notna().any() else np.nan),
        seller_state   = ("seller_state",     lambda x: x.mode()[0] if x.notna().any() else np.nan),
        avg_weight_g   = ("product_weight_g", "mean"),
    ).reset_index()

    # merge everything onto orders
    df = orders.merge(items_agg,  on="order_id",   how="inner")
    df = df.merge(pay_agg,        on="order_id",   how="left")
    df = df.merge(rev_agg,        on="order_id",   how="left")
    df = df.merge(
        customers[["customer_id", "customer_state", "customer_city"]],
        on="customer_id", how="left"
    )

    print(f"[merge] master shape after joining all tables: {df.shape}")
    return df


# ── 6. Filter orders ───────────────────────────────────────────────────────────
def filter_orders(df):
    before = len(df)
    df = df[df["order_status"] == "delivered"].copy()
    print(f"[filter] kept 'delivered' orders: {before:,} → {len(df):,}")
    return df


# ── 7. Handle missing values ───────────────────────────────────────────────────
def handle_missing(df):
    missing_before = df.isnull().sum().sum()

    df["review_score"]   = df["review_score"].fillna(df["review_score"].median())
    df["avg_weight_g"]   = df["avg_weight_g"].fillna(df["avg_weight_g"].median())
    df["category"]       = df["category"].fillna("Unknown")
    df["seller_state"]   = df["seller_state"].fillna("Unknown")
    df["payment_type"]   = df["payment_type"].fillna("Unknown")

    missing_after = df.isnull().sum().sum()
    print(f"[missing] {missing_before:,} → {missing_after:,} null values")
    return df


# ── 8. Parse dates & feature engineering ──────────────────────────────────────
def feature_engineering(df):
    for col in ["order_purchase_timestamp", "order_delivered_customer_date",
                "order_estimated_delivery_date"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    df["purchase_date"]    = df["order_purchase_timestamp"].dt.date
    df["year"]             = df["order_purchase_timestamp"].dt.year
    df["month"]            = df["order_purchase_timestamp"].dt.month
    df["quarter"]          = df["order_purchase_timestamp"].dt.quarter
    df["day_of_week"]      = df["order_purchase_timestamp"].dt.day_name()
    df["total_order_value"]= np.round(df["revenue"] + df["freight"], 2)
    df["delivery_days"]    = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.days
    df["early_delivery"]   = (
        df["order_delivered_customer_date"] <= df["order_estimated_delivery_date"]
    ).astype(int)

    # remove rows with invalid dates
    df = df[df["delivery_days"].between(0, 180)].copy()
    print(f"[features] added year/month/quarter/delivery_days/early_delivery")
    print(f"[features] final shape: {df.shape}")
    return df


# ── 9. Save ────────────────────────────────────────────────────────────────────
def save(df):
    df.to_csv(MASTER_PATH, index=False)
    print(f"[save] master dataset → {MASTER_PATH}  ({len(df):,} rows)")


# ── Pipeline ───────────────────────────────────────────────────────────────────
def clean_pipeline():
    orders, items, payments, reviews, products, customers, sellers, cat_trans = load_raw()
    df = merge_tables(orders, items, payments, reviews, products, customers, sellers, cat_trans)
    df = filter_orders(df)
    df = handle_missing(df)
    df = feature_engineering(df)
    save(df)
    print("=" * 60)
    print("  Pipeline complete ✓")
    print("=" * 60)
    return df


if __name__ == "__main__":
    clean_pipeline()
