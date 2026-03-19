"""
analysis.py
-----------
Exploratory analysis: sales trends across product categories and regions.
Generates summary insights and saves charts to reports/.
"""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from pathlib import Path

CLEANED_PATH = Path("data/cleaned_sales.csv")
REPORTS_DIR  = Path("reports")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

PALETTE = {
    "Electronics"   : "#4C72B0",
    "Clothing"      : "#DD8452",
    "Books"         : "#55A868",
    "Home & Kitchen": "#C44E52",
    "Sports"        : "#8172B3",
}
REGION_COLORS = ["#2196F3", "#FF5722", "#4CAF50", "#FF9800"]


# ── helpers ────────────────────────────────────────────────────────────────────
def fmt_k(x, _):
    return f"${x/1_000:.0f}K" if x >= 1_000 else f"${x:.0f}"


def save(fig, name):
    path = REPORTS_DIR / name
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved → {path}")


# ── plots ──────────────────────────────────────────────────────────────────────
def plot_revenue_by_category(df):
    rev = df.groupby("category")["revenue"].sum().sort_values(ascending=True)
    colors = [PALETTE.get(c, "#888") for c in rev.index]

    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(rev.index, rev.values, color=colors, edgecolor="white", height=0.6)
    ax.bar_label(bars, labels=[f"${v/1_000:.1f}K" for v in rev.values],
                 padding=4, fontsize=9)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax.set_xlabel("Total Revenue")
    ax.set_title("Total Revenue by Product Category", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "01_revenue_by_category.png")


def plot_monthly_trend(df):
    monthly = df.groupby("month")["revenue"].sum()
    month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"]

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(monthly.index, monthly.values, marker="o", linewidth=2,
            color="#4C72B0", markerfacecolor="white", markeredgewidth=2, markersize=7)
    ax.fill_between(monthly.index, monthly.values, alpha=0.12, color="#4C72B0")
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(month_labels)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Revenue")
    ax.set_title("Monthly Revenue Trend (2023)", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "02_monthly_revenue_trend.png")


def plot_revenue_by_region(df):
    rev = df.groupby("region")["revenue"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(rev.index, rev.values, color=REGION_COLORS[:len(rev)],
                  edgecolor="white", width=0.55)
    ax.bar_label(bars, labels=[f"${v/1_000:.1f}K" for v in rev.values],
                 padding=4, fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax.set_xlabel("Region")
    ax.set_ylabel("Total Revenue")
    ax.set_title("Revenue by Region", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "03_revenue_by_region.png")


def plot_category_region_heatmap(df):
    pivot = df.pivot_table(values="revenue", index="category",
                           columns="region", aggfunc="sum") / 1_000

    fig, ax = plt.subplots(figsize=(8, 5))
    im = ax.imshow(pivot.values, cmap="Blues", aspect="auto")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            val = pivot.values[i, j]
            ax.text(j, i, f"${val:.1f}K",
                    ha="center", va="center", fontsize=9,
                    color="white" if val > pivot.values.max() * 0.65 else "black")
    plt.colorbar(im, ax=ax, label="Revenue ($K)")
    ax.set_title("Revenue Heatmap: Category × Region", fontsize=13, fontweight="bold")
    fig.tight_layout()
    save(fig, "04_category_region_heatmap.png")


def plot_quarterly_by_category(df):
    qtr = df.groupby(["quarter", "category"])["revenue"].sum().unstack(fill_value=0)

    x     = np.arange(4)
    width = 0.15
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, cat in enumerate(qtr.columns):
        offset = (i - len(qtr.columns) / 2) * width + width / 2
        ax.bar(x + offset, qtr[cat].values, width,
               label=cat, color=PALETTE.get(cat, "#888"), edgecolor="white")
    ax.set_xticks(x)
    ax.set_xticklabels(["Q1", "Q2", "Q3", "Q4"])
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax.set_ylabel("Revenue")
    ax.set_title("Quarterly Revenue by Category", fontsize=13, fontweight="bold")
    ax.legend(loc="upper left", fontsize=8, ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "05_quarterly_by_category.png")


# ── summary ────────────────────────────────────────────────────────────────────
def generate_summary(df) -> pd.DataFrame:
    summary = df.groupby("category").agg(
        total_orders   = ("order_id",  "count"),
        total_revenue  = ("revenue",   "sum"),
        avg_order_value= ("revenue",   "mean"),
        avg_discount   = ("discount_pct","mean"),
        net_profit     = ("profit_after_discount","sum"),
    ).round(2)
    summary["revenue_share_%"] = (
        summary["total_revenue"] / summary["total_revenue"].sum() * 100
    ).round(1)
    summary = summary.sort_values("total_revenue", ascending=False)

    path = REPORTS_DIR / "summary_by_category.csv"
    summary.to_csv(path)
    print(f"  saved → {path}")
    return summary


# ── main ───────────────────────────────────────────────────────────────────────
def run_analysis():
    print("=" * 55)
    print("  E-Commerce Sales Analysis")
    print("=" * 55)
    df = pd.read_csv(CLEANED_PATH, parse_dates=["date"])
    print(f"[load]  {len(df):,} rows loaded from {CLEANED_PATH}")

    print("\n[charts]")
    plot_revenue_by_category(df)
    plot_monthly_trend(df)
    plot_revenue_by_region(df)
    plot_category_region_heatmap(df)
    plot_quarterly_by_category(df)

    print("\n[summary]")
    summary = generate_summary(df)
    print(summary.to_string())

    total = df["revenue"].sum()
    top_cat = summary.index[0]
    top_region = df.groupby("region")["revenue"].sum().idxmax()
    best_month = df.groupby("month")["revenue"].sum().idxmax()

    print(f"""
╔══════════════════════════════════════════════════╗
║          KEY BUSINESS INSIGHTS                   ║
╠══════════════════════════════════════════════════╣
║  Total Revenue  : ${total:,.0f}                    
║  Top Category   : {top_cat}                        
║  Top Region     : {top_region}                     
║  Best Month     : Month {best_month}               
╚══════════════════════════════════════════════════╝
""")
    print("=" * 55)
    print("  Analysis complete ✓")
    print("=" * 55)


if __name__ == "__main__":
    run_analysis()
