"""
analysis.py
-----------
Exploratory analysis of the Olist Brazilian E-Commerce dataset.
Produces 7 charts + business summary saved to reports/
"""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from pathlib import Path

MASTER_PATH = Path("data/cleaned/olist_master.csv")
REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

BLUE    = "#4C72B0"
ORANGE  = "#DD8452"
GREEN   = "#55A868"
RED     = "#C44E52"
PURPLE  = "#8172B3"
PALETTE = [BLUE, ORANGE, GREEN, RED, PURPLE, "#CCB974", "#64B5CD", "#8C8C8C"]


def save(fig, name):
    path = REPORTS_DIR / name
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved → {path}")


def fmt_k(x, _):
    if x >= 1_000_000: return f"R${x/1_000_000:.1f}M"
    if x >= 1_000:     return f"R${x/1_000:.0f}K"
    return f"R${x:.0f}"


# ── Chart 1: Top 10 categories by revenue ─────────────────────────────────────
def plot_top_categories(df):
    top = (df.groupby("category")["revenue"]
             .sum()
             .sort_values(ascending=False)
             .head(10))

    fig, ax = plt.subplots(figsize=(10, 5))
    colors = [BLUE if i == 0 else "#A8BDD6" for i in range(len(top))]
    bars = ax.barh(top.index[::-1], top.values[::-1], color=colors[::-1],
                   edgecolor="white", height=0.65)
    ax.bar_label(bars, labels=[fmt_k(v, None) for v in top.values[::-1]],
                 padding=4, fontsize=8)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax.set_title("Top 10 Product Categories by Revenue", fontsize=13, fontweight="bold")
    ax.set_xlabel("Total Revenue (BRL)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "01_top_categories_revenue.png")


# ── Chart 2: Monthly order volume & revenue trend ─────────────────────────────
def plot_monthly_trend(df):
    df18 = df[df["year"].isin([2017, 2018])].copy()
    monthly = df18.groupby(["year", "month"]).agg(
        orders  = ("order_id", "count"),
        revenue = ("revenue",  "sum")
    ).reset_index()
    monthly["period"] = pd.to_datetime(
        monthly["year"].astype(str) + "-" + monthly["month"].astype(str).str.zfill(2)
    )
    monthly = monthly.sort_values("period")

    fig, ax1 = plt.subplots(figsize=(12, 5))
    ax2 = ax1.twinx()
    ax1.bar(range(len(monthly)), monthly["orders"], color=BLUE, alpha=0.6,
            label="Orders", width=0.6)
    ax2.plot(range(len(monthly)), monthly["revenue"], color=ORANGE, lw=2.5,
             marker="o", ms=5, markerfacecolor="white", markeredgewidth=2,
             label="Revenue")

    labels = [p.strftime("%b %Y") for p in monthly["period"]]
    ax1.set_xticks(range(len(monthly)))
    ax1.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax1.set_ylabel("Number of Orders", color=BLUE)
    ax2.set_ylabel("Revenue (BRL)", color=ORANGE)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax1.set_title("Monthly Order Volume & Revenue (2017–2018)", fontsize=13, fontweight="bold")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    ax1.spines[["top"]].set_visible(False)
    fig.tight_layout()
    save(fig, "02_monthly_trend.png")


# ── Chart 3: Revenue by customer state (top 10) ───────────────────────────────
def plot_revenue_by_state(df):
    state_rev = (df.groupby("customer_state")["revenue"]
                   .sum()
                   .sort_values(ascending=False)
                   .head(10))

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(state_rev.index, state_rev.values,
                  color=PALETTE[:len(state_rev)], edgecolor="white", width=0.6)
    ax.bar_label(bars, labels=[fmt_k(v, None) for v in state_rev.values],
                 padding=4, fontsize=8)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax.set_title("Top 10 States by Revenue", fontsize=13, fontweight="bold")
    ax.set_xlabel("Customer State")
    ax.set_ylabel("Total Revenue (BRL)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "03_revenue_by_state.png")


# ── Chart 4: Payment type distribution ────────────────────────────────────────
def plot_payment_types(df):
    pay = df["payment_type"].value_counts()
    labels = [p.replace("_", " ").title() for p in pay.index]

    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        pay.values, labels=labels, autopct="%1.1f%%",
        colors=PALETTE[:len(pay)], startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 2}
    )
    for at in autotexts:
        at.set_fontsize(9)
    ax.set_title("Payment Type Distribution", fontsize=13, fontweight="bold")
    fig.tight_layout()
    save(fig, "04_payment_types.png")


# ── Chart 5: Review score distribution ────────────────────────────────────────
def plot_review_scores(df):
    scores = df["review_score"].round().value_counts().sort_index()
    colors = [RED, ORANGE, "#FFD700", GREEN, BLUE]

    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(scores.index, scores.values, color=colors, edgecolor="white", width=0.6)
    ax.bar_label(bars, labels=[f"{v:,}" for v in scores.values], padding=4, fontsize=9)
    ax.set_xlabel("Review Score")
    ax.set_ylabel("Number of Orders")
    ax.set_title("Customer Review Score Distribution", fontsize=13, fontweight="bold")
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "05_review_scores.png")


# ── Chart 6: Delivery time distribution ───────────────────────────────────────
def plot_delivery_times(df):
    delivery = df["delivery_days"].dropna()
    delivery = delivery[delivery <= 60]

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.hist(delivery, bins=40, color=BLUE, edgecolor="white", alpha=0.85)
    ax.axvline(delivery.mean(),   color=RED,    lw=2, linestyle="--",
               label=f"Mean: {delivery.mean():.1f} days")
    ax.axvline(delivery.median(), color=ORANGE, lw=2, linestyle="--",
               label=f"Median: {delivery.median():.1f} days")
    ax.set_xlabel("Delivery Days")
    ax.set_ylabel("Number of Orders")
    ax.set_title("Delivery Time Distribution", fontsize=13, fontweight="bold")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "06_delivery_time_distribution.png")


# ── Chart 7: Average review score by category (top 15) ────────────────────────
def plot_review_by_category(df):
    cat_review = (df.groupby("category")
                    .agg(avg_score=("review_score","mean"), orders=("order_id","count"))
                    .query("orders >= 200")
                    .sort_values("avg_score", ascending=False)
                    .head(15))

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = [GREEN if s >= 4.0 else ORANGE if s >= 3.5 else RED
              for s in cat_review["avg_score"]]
    bars = ax.barh(cat_review.index[::-1], cat_review["avg_score"][::-1],
                   color=colors[::-1], edgecolor="white", height=0.65)
    ax.bar_label(bars, labels=[f"{v:.2f}" for v in cat_review["avg_score"][::-1]],
                 padding=4, fontsize=8)
    ax.set_xlim(3, 5)
    ax.axvline(4.0, color="gray", lw=1, linestyle="--", alpha=0.5)
    ax.set_title("Average Review Score by Category (min 200 orders)",
                 fontsize=13, fontweight="bold")
    ax.set_xlabel("Average Review Score")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "07_review_score_by_category.png")


# ── Summary table ──────────────────────────────────────────────────────────────
def generate_summary(df):
    summary = df.groupby("category").agg(
        total_orders      = ("order_id",       "count"),
        total_revenue     = ("revenue",         "sum"),
        avg_order_value   = ("revenue",         "mean"),
        avg_review_score  = ("review_score",    "mean"),
        avg_delivery_days = ("delivery_days",   "mean"),
        on_time_pct       = ("early_delivery",  "mean"),
    ).round(2)
    summary["revenue_share_%"] = (
        summary["total_revenue"] / summary["total_revenue"].sum() * 100
    ).round(1)
    summary = summary.sort_values("total_revenue", ascending=False)
    path = REPORTS_DIR / "summary_by_category.csv"
    summary.to_csv(path)
    print(f"  saved → {path}")
    return summary


# ── Main ───────────────────────────────────────────────────────────────────────
def run_analysis():
    print("=" * 60)
    print("  Olist E-Commerce Sales Analysis")
    print("=" * 60)
    df = pd.read_csv(MASTER_PATH)
    print(f"[load] {len(df):,} cleaned orders loaded")

    print("\n[charts]")
    plot_top_categories(df)
    plot_monthly_trend(df)
    plot_revenue_by_state(df)
    plot_payment_types(df)
    plot_review_scores(df)
    plot_delivery_times(df)
    plot_review_by_category(df)

    print("\n[summary]")
    summary = generate_summary(df)
    print(summary.head(10).to_string())

    total    = df["revenue"].sum()
    top_cat  = summary.index[0]
    top_st   = df.groupby("customer_state")["revenue"].sum().idxmax()
    avg_del  = df["delivery_days"].mean()
    on_time  = df["early_delivery"].mean() * 100
    avg_rev  = df["review_score"].mean()

    print(f"""
╔══════════════════════════════════════════════════════╗
║           KEY BUSINESS INSIGHTS                      ║
╠══════════════════════════════════════════════════════╣
║  Total Revenue      : R${total:>12,.0f}              
║  Total Orders       : {len(df):>12,}              
║  Top Category       : {top_cat:<30}
║  Top State          : {top_st:<30}
║  Avg Delivery Time  : {avg_del:>8.1f} days               
║  On-Time Delivery   : {on_time:>8.1f}%                  
║  Avg Review Score   : {avg_rev:>8.2f} / 5.0              
╚══════════════════════════════════════════════════════╝
""")
    print("=" * 60)
    print("  Analysis complete ✓")
    print("=" * 60)


if __name__ == "__main__":
    run_analysis()
