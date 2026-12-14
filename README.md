# Retail Sales and Inventory Performance - Store Chain 2025 (Power BI)

A Power BI dashboard for a chain of 20 stores (5 Hypermarkets, 9 Mini stores, 6 Supermarkets) that brings sales, profit and inventory for 2025 into one view.

**Full case study with all findings:** [Read on Notion](https://app.notion.com/p/Retail-Sales-Analytics-Revenue-Profit-and-Inventory-Performance-across-a-Store-Chain-2025-3fbe59cfe3f58175bff2d3ed6789b025)

> The dataset is simulated for portfolio practice. It does not describe a real company.

![Overview page](images/dashboard_overview.png)

## Business questions

1. Which store types and product categories drive revenue and profit?
2. How do sales move across the year, and is there a seasonal pattern?
3. Does the chain hold too much or too little stock?

## Key results

| Metric | Value |
|---|---|
| Total revenue | 266.12K |
| Total profit | 75.58K (28.4% margin) |
| Units sold | 10,402 |
| Stock on hand | 9,785 units, about 94% of a full year of sales |

- **Two categories carry the profit.** Dairy (36.4%) and Personal Care (32.3%) bring about 69% of total profit, while Snack brings only 5%.
- **Mini stores lead on volume, Hypermarkets on efficiency.** Mini stores make the most revenue in total (120.29K) because there are 9 of them, but a Hypermarket earns more per store (14.15K revenue and 4.35K profit, against 13.37K and 3.31K for a Mini store).
- **Seasonality.** Revenue peaks in March (28.1K) and September (27.8K) and is lowest in August (15.5K).
- **Inventory is heavy.** Stock on hand almost equals a full year of units sold, which ties up working capital.

![Monthly revenue and profit](images/monthly_revenue_profit.png)

## Dashboard pages

| Page | What it shows |
|---|---|
| Introduction | Purpose, audience and navigation buttons |
| Overview | KPI cards (revenue, profit, units, stock), monthly trend, revenue split by store type and channel, detail table, slicers |
| Inventory & Product | Profit by category, stock on hand against system stock and reorder point, stock tooltip |
| Store | Profit by store, average revenue and profit per store |

![Inventory and product page](images/dashboard_inventory.png)
![Store page](images/dashboard_store.png)

## Data and model

- **Source:** one flat table of 1,000 sales records (`data/retail_sales_inventory_raw_data.xlsx`), 20 columns covering store, product, sale and inventory fields.
- **Cleaning:** the three inventory columns (`stock_on_hand`, `stock_system`, `reorder_point`) were empty in 673 of 1,000 rows. Blanks were converted to nulls in Python and filled with simulated values (`data/retail_sales_inventory_clean.xlsx`).
- **Star schema:** one fact table `Fact_sales` and dimensions `Dim_store` (20 stores), `Dim_product` (100 products), `Dim_inventory` and `Dim_date`. Duplicates were removed in Power Query so each dimension has one row per key, and every relationship is many-to-one from the fact table.
- **DAX measures:** Total Revenue, Total Profit, Total Units, Total Stores, Total stock on hand, Avg Revenue per Store, Avg Profit per Store. Profit is revenue minus units sold times unit cost.

![Data model](images/data_model.png)

## Reproduce the numbers in Python

`src/build_star_schema.py` rebuilds the same star schema in pandas and recomputes the KPIs, so the dashboard figures can be checked outside Power BI.

```bash
pip install -r requirements.txt
python src/build_star_schema.py
```

It writes `results/kpi_summary.csv`, `monthly_revenue_profit.csv`, `profit_by_category.csv`, `store_type_summary.csv` and the monthly chart in `images/`.

## Repository structure

```
data/      raw and cleaned Excel data
powerbi/   Power BI report (.pbix)
src/       Python script that rebuilds the star schema and KPIs
results/   KPI tables produced by the script
images/    dashboard screenshots and charts
```

## Tools

Power BI (Power Query, DAX, star schema), Excel, Python (pandas, matplotlib)

## Limitations

- The data is simulated, and most inventory values were filled, so inventory findings show the method rather than a real stock problem.
- Stock is a single snapshot per product, so the report cannot track stock over time.
- In this dataset revenue is not always units sold times list price, so profit relies on the recorded revenue.

## Author

Nguyen Dinh Trieu - [GitHub](https://github.com/trieusonovich)
