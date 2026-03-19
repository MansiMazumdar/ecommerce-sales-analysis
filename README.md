# Olist Brazilian E-Commerce — Data Cleaning & Analysis

A complete data science project using the **real Olist Brazilian E-Commerce dataset** from Kaggle — 100,000+ genuine orders from 2016–2018.

[![CI](https://github.com/MansiMazumdar/olist-ecommerce-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/MansiMazumdar/olist-ecommerce-analysis/actions)

---

## Project Highlights

- **Merged 8 raw CSV tables** into a single analysis-ready master dataset
- **Translated** 73 Portuguese product category names to English
- **Handled missing values**, filtered cancelled/invalid orders, and standardised formats
- **Engineered features** — delivery days, on-time delivery flag, total order value
- **Identified sales trends** across product categories and Brazilian states
- **Generated business insights** on revenue, delivery performance, and customer satisfaction

---

## Dataset

**Source:** [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle)

| File | Rows | Description |
|------|------|-------------|
| `olist_orders_dataset.csv` | 99,441 | Order status and timestamps |
| `olist_order_items_dataset.csv` | 112,650 | Items, prices, freight |
| `olist_order_payments_dataset.csv` | 103,886 | Payment type and value |
| `olist_order_reviews_dataset.csv` | 99,224 | Customer review scores |
| `olist_products_dataset.csv` | 32,951 | Product categories and dimensions |
| `olist_customers_dataset.csv` | 99,441 | Customer location |
| `olist_sellers_dataset.csv` | 3,095 | Seller location |
| `product_category_name_translation.csv` | 71 | Portuguese → English |

---

## Project Structure

```
olist-ecommerce-analysis/
├── data/
│   ├── raw/                        # All 8 original Kaggle CSVs
│   └── cleaned/
│       └── olist_master.csv        # Merged & cleaned master dataset
├── notebooks/
│   └── olist_analysis.ipynb        # Interactive Jupyter walkthrough
├── reports/
│   ├── 01_top_categories_revenue.png
│   ├── 02_monthly_trend.png
│   ├── 03_revenue_by_state.png
│   ├── 04_payment_types.png
│   ├── 05_review_scores.png
│   ├── 06_delivery_time_distribution.png
│   ├── 07_review_score_by_category.png
│   └── summary_by_category.csv
├── src/
│   ├── data_cleaning.py            # Full cleaning & merging pipeline
│   ├── analysis.py                 # EDA + chart generation
│   └── run_pipeline.py             # Single entry point
├── tests/
│   └── test_cleaning.py            # 6 unit tests (unittest)
├── .github/workflows/ci.yml        # GitHub Actions CI
├── requirements.txt
└── README.md
```

---

## Quickstart

```bash
git clone https://github.com/MansiMazumdar/olist-ecommerce-analysis.git
cd olist-ecommerce-analysis

python -m venv venv
source venv/bin/activate      # Mac/Linux
pip install -r requirements.txt
```

**Download the dataset** from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place all 8 CSVs into `data/raw/`.

**Run the full pipeline:**
```bash
python src/run_pipeline.py
```

**Run tests:**
```bash
python -m unittest discover tests/ -v
```

---

## Key Findings

| Metric | Value |
|--------|-------|
| Total Revenue | R$13,217,152 |
| Total Delivered Orders | 96,456 |
| Top Category | Health & Beauty |
| Top State | São Paulo (SP) |
| Average Delivery Time | 12.1 days |
| On-Time Delivery Rate | 91.9% |
| Average Review Score | 4.16 / 5.0 |

---

## Data Cleaning Steps

| Issue | Treatment |
|-------|-----------|
| 8 separate tables | Merged on `order_id`, `product_id`, `customer_id`, `seller_id` |
| Portuguese category names | Joined with translation table; fallback to title-cased original |
| Cancelled / invalid orders | Filtered — kept `delivered` status only |
| Missing review scores | Filled with column median |
| Missing category names | Filled with `"Unknown"` |
| Mixed timestamp formats | `pd.to_datetime(errors='coerce')` |
| Invalid delivery times | Removed rows with negative or >180 day delivery |

---

## Feature Engineering

| Feature | Description |
|---------|-------------|
| `revenue` | Sum of item prices per order |
| `total_order_value` | Revenue + freight |
| `delivery_days` | Days from purchase to delivery |
| `early_delivery` | 1 if delivered before estimated date |
| `year`, `month`, `quarter` | Extracted from purchase timestamp |
| `day_of_week` | Day name of purchase |

---

## Tech Stack

**Python 3.10+** · **Pandas** · **NumPy** · **Matplotlib** · **unittest**

---

## License

MIT
