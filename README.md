# E-Commerce Sales Data Cleaning and Analysis

A complete data science project that demonstrates end-to-end data cleaning and exploratory analysis on a synthetic e-commerce sales dataset using **Pandas** and **NumPy**.

---

## Project Highlights

- **Cleaned and prepared** a raw sales dataset using Pandas and NumPy
- **Identified and handled** missing values, duplicate records, and inconsistent categories
- **Standardised** data formats and performed feature transformations for analysis
- **Conducted exploratory analysis** to identify sales trends across product categories and regions
- **Generated summary insights** to support business decision-making and reporting

---

## Project Structure

```
ecommerce-sales-analysis/
├── data/
│   ├── raw_sales.csv          # Generated raw (messy) dataset
│   └── cleaned_sales.csv      # Output of the cleaning pipeline
├── notebooks/
│   └── sales_analysis.ipynb   # Interactive walkthrough notebook
├── reports/
│   ├── 01_revenue_by_category.png
│   ├── 02_monthly_revenue_trend.png
│   ├── 03_revenue_by_region.png
│   ├── 04_category_region_heatmap.png
│   ├── 05_quarterly_by_category.png
│   └── summary_by_category.csv
├── src/
│   ├── generate_data.py        # Synthetic data generator
│   ├── data_cleaning.py        # Full cleaning pipeline
│   ├── analysis.py             # EDA + chart generation
│   └── run_all.py              # Helper module runner
├── tests/
│   └── test_cleaning.py        # Unit tests (unittest)
├── run_pipeline.py             # ← Single entry point for everything
├── requirements.txt
└── README.md
```

---

## Quickstart

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/ecommerce-sales-analysis.git
cd ecommerce-sales-analysis
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the full pipeline
```bash
python run_pipeline.py
```

This single command will:
1. Generate `data/raw_sales.csv` (1 030 rows with injected noise)
2. Clean the data → `data/cleaned_sales.csv`
3. Produce 5 charts + a CSV summary inside `reports/`

---

## Running Individual Steps

```bash
# Generate raw data only
python src/generate_data.py

# Clean data only (requires raw_sales.csv)
python src/data_cleaning.py

# Run analysis only (requires cleaned_sales.csv)
python src/analysis.py
```

---

## Running Tests

```bash
python -m unittest discover tests/ -v
```

All 8 unit tests cover: duplicate removal, category standardisation, missing-value handling, and feature engineering correctness.

---

## Key Findings (sample run)

| Category       | Total Revenue | Revenue Share |
|----------------|--------------|---------------|
| Electronics    | ~$668K       | ~26%          |
| Clothing       | ~$543K       | ~21%          |
| Home & Kitchen | ~$504K       | ~19%          |
| Books          | ~$476K       | ~18%          |
| Sports         | ~$402K       | ~16%          |

- **Top Region:** North  
- **Peak Month:** August  
- **Total Revenue:** ~$2.6M

---

## Data Cleaning Steps

| Issue | Treatment |
|-------|-----------|
| Duplicate rows (~3%) | `DataFrame.drop_duplicates()` |
| Inconsistent category labels (`"electronics"`, `"CLOTHING"`, `"Electronicss"`) | Lowercase → mapping dict → title-case |
| Inconsistent region labels (`"norht"`, `"EAST"`, `"Est"`) | Same approach |
| Mixed date formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `MM-DD-YYYY`) | `pd.to_datetime(format='mixed')` |
| Missing numerical values (~6–7% per column) | Filled with column **median** |
| Missing categorical values (~3–4% per column) | Filled with column **mode** |

---

## Feature Engineering

| Feature | Description |
|---------|-------------|
| `profit_after_discount` | `revenue × (1 − discount_pct)` |
| `month` | Integer month (1–12) |
| `quarter` | Q1–Q4 |
| `year` | Year extracted from date |

---

## Tech Stack

- **Python 3.10+**
- **Pandas** — data loading, cleaning, aggregation
- **NumPy** — numerical operations, feature transforms
- **Matplotlib** — chart generation
- **unittest** — test suite

---

## License

MIT
