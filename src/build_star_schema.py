"""Rebuild the star schema used in the Power BI model and recompute the headline KPIs.

The Power BI report loads the cleaned workbook and builds one fact table (sales)
and four dimensions (store, product, inventory, date). This script repeats the same
steps in pandas so the numbers on the dashboard can be checked outside Power BI.

Usage:
    python src/build_star_schema.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "retail_sales_inventory_clean.xlsx"
RESULTS = ROOT / "results"
IMAGES = ROOT / "images"


def load_data() -> pd.DataFrame:
    df = pd.read_excel(DATA, sheet_name="Data")
    df["date"] = pd.to_datetime(df["date"])
    return df


def build_star_schema(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Split the flat table into a fact table and dimensions (one row per key)."""
    fact_sales = df[["sale_id", "store_id", "product_id", "date",
                     "units_sold", "revenue", "promotion_flag"]].copy()
    dim_store = (df[["store_id", "store_type", "manager", "region", "size", "channel"]]
                 .drop_duplicates("store_id").reset_index(drop=True))
    dim_product = (df[["product_id", "category", "brand", "price", "cost"]]
                   .drop_duplicates("product_id").reset_index(drop=True))
    dim_inventory = (df[["product_id", "stock_on_hand", "stock_system", "reorder_point"]]
                     .drop_duplicates("product_id").reset_index(drop=True))
    dates = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    dim_date = pd.DataFrame({"date": dates, "year": dates.year, "month": dates.month,
                             "month_name": dates.strftime("%b"), "day": dates.day})
    return {"fact_sales": fact_sales, "dim_store": dim_store, "dim_product": dim_product,
            "dim_inventory": dim_inventory, "dim_date": dim_date}


def compute_kpis(t: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    sales = (t["fact_sales"]
             .merge(t["dim_product"], on="product_id")
             .merge(t["dim_store"], on="store_id"))
    sales["profit"] = sales["revenue"] - sales["units_sold"] * sales["cost"]

    total_revenue = sales["revenue"].sum()
    total_profit = sales["profit"].sum()
    total_units = sales["units_sold"].sum()
    stock = t["dim_inventory"]["stock_on_hand"].sum()
    kpis = pd.DataFrame({
        "metric": ["Total Revenue", "Total Profit", "Profit Margin", "Total Units",
                   "Total Stores", "Total stock on hand", "Stock / units sold"],
        "value": [round(total_revenue, 2), round(total_profit, 2),
                  round(total_profit / total_revenue, 4), total_units,
                  t["dim_store"].shape[0], stock, round(stock / total_units, 4)],
    })

    monthly = (sales.groupby(sales["date"].dt.month)
               .agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
               .round(2).rename_axis("month").reset_index())

    by_category = (sales.groupby("category")
                   .agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
                   .sort_values("profit", ascending=False))
    by_category["profit_share"] = by_category["profit"] / total_profit
    by_category = by_category.round(4).reset_index()

    by_store_type = (sales.groupby("store_type")
                     .agg(revenue=("revenue", "sum"), profit=("profit", "sum"),
                          stores=("store_id", "nunique")))
    by_store_type["avg_revenue_per_store"] = by_store_type["revenue"] / by_store_type["stores"]
    by_store_type["avg_profit_per_store"] = by_store_type["profit"] / by_store_type["stores"]
    by_store_type = by_store_type.round(2).reset_index()

    return {"kpi_summary": kpis, "monthly_revenue_profit": monthly,
            "profit_by_category": by_category, "store_type_summary": by_store_type}


def plot_monthly(monthly: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(monthly["month"], monthly["revenue"] / 1000, marker="o", label="Revenue")
    ax.plot(monthly["month"], monthly["profit"] / 1000, marker="o", label="Profit")
    ax.set_xticks(range(1, 13))
    ax.set_xlabel("Month (2025)")
    ax.set_ylabel("Thousands")
    ax.set_title("Monthly revenue and profit")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(IMAGES / "monthly_revenue_profit.png", dpi=150)
    plt.close(fig)


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    IMAGES.mkdir(exist_ok=True)
    tables = build_star_schema(load_data())
    for name, table in tables.items():
        print(f"{name:<14} {table.shape[0]:>5} rows")
    outputs = compute_kpis(tables)
    for name, table in outputs.items():
        table.to_csv(RESULTS / f"{name}.csv", index=False)
    plot_monthly(outputs["monthly_revenue_profit"])
    print(outputs["kpi_summary"].to_string(index=False))


if __name__ == "__main__":
    main()
