"""
generate_data.py
Generates a realistic raw (messy) e-commerce sales CSV for demonstration.
"""

import numpy as np
import pandas as pd
import random
from pathlib import Path

RAW_PATH = Path("data/raw_sales.csv")

CATEGORIES_MESSY = [
    "Electronics", "electronics", "ELECTRONICS", "Electronicss",
    "Clothing", "clothing", "CLOTHING", "Cloth",
    "Books", "books", "BOOKS",
    "Home & Kitchen", "home & kitchen", "HOME & KITCHEN",
    "Sports", "sports", "SPORTS",
]

REGIONS_MESSY = [
    "North", "north", "NORTH", "Norht",
    "South", "south", "SOUTH",
    "East", "east", "EAST", "Est",
    "West", "west", "WEST",
]


def random_date():
    start = pd.Timestamp("2023-01-01")
    dt    = start + pd.Timedelta(days=random.randint(0, 364))
    fmt   = random.choice(["%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y"])
    return dt.strftime(fmt)


def main(n: int = 1000, seed: int = 42):
    np.random.seed(seed)
    random.seed(seed)

    records = []
    for i in range(n):
        qty     = random.randint(1, 20)
        price   = round(random.uniform(5, 500), 2)
        revenue = round(qty * price * random.uniform(0.95, 1.05), 2)

        if random.random() < 0.07: qty      = None
        if random.random() < 0.06: price    = None
        if random.random() < 0.05: revenue  = None
        if random.random() < 0.04: region   = None
        else:                      region   = random.choice(REGIONS_MESSY)
        if random.random() < 0.03: category = None
        else:                      category = random.choice(CATEGORIES_MESSY)

        records.append({
            "order_id"    : f"ORD-{i+1:05d}",
            "date"        : random_date(),
            "category"    : category,
            "region"      : region,
            "quantity"    : qty,
            "unit_price"  : price,
            "revenue"     : revenue,
            "customer_id" : f"CUST-{random.randint(1, 300):04d}",
            "product_id"  : f"PROD-{random.randint(1, 50):03d}",
            "discount_pct": round(random.uniform(0, 0.30), 2),
        })

    # inject ~3 % duplicates
    dupes = random.sample(records, int(n * 0.03))
    records.extend(dupes)
    random.shuffle(records)

    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(records)
    df.to_csv(RAW_PATH, index=False)
    print(f"[generate]   {len(df):,} rows written to {RAW_PATH}")
    return df


if __name__ == "__main__":
    main()
