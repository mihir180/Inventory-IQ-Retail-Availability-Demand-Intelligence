from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parents[1]
CLEAN_DIR = BASE_DIR / "02_Cleaned_Data"
EDA_DIR = BASE_DIR / "07_Documentation" / "EDA"

EDA_DIR.mkdir(parents=True, exist_ok=True)

# Chart styling
sns.set_theme(style="whitegrid")

PURPLE = "#7026BD"
DARK_PURPLE = "#4C167D"
PINK = "#E5486D"

report = []

def log(message):
    print(message)
    report.append(str(message))

# Columns required for daily analysis
columns = [
    "Date",
    "City_ID",
    "Store_ID",
    "Product_ID",
    "Category_Level_1",
    "Normalized_Sales",
    "Stockout_Hours",
    "Stockout_Flag",
    "Zero_Sales_Flag",
    "Zero_Sales_With_Stockout",
    "Discount_Anomaly",
    "Stockout_Severity",
    "Promotion_Flag",
    "Holiday_Flag",
    "Dataset_Split"
]

group_columns = {
    "daily": ["Date"],
    "category": ["Category_Level_1"],
    "city": ["City_ID"],
    "store": ["City_ID", "Store_ID"],
    "product": ["Product_ID"],
    "promotion": ["Promotion_Flag"],
    "holiday": ["Holiday_Flag"],
    "severity": ["Stockout_Severity"],
    "split": ["Dataset_Split"]
}

results = {name: [] for name in group_columns}

def summarize(df, keys):

    return df.groupby(
        keys,
        observed=True
    ).agg(
        Records=("Normalized_Sales", "size"),
        Total_Sales=("Normalized_Sales", "sum"),
        Stockout_Records=("Stockout_Flag", "sum"),
        Total_Stockout_Hours=("Stockout_Hours", "sum"),
        Zero_Sales=("Zero_Sales_Flag", "sum"),
        Zero_Sales_With_Stockout=(
            "Zero_Sales_With_Stockout", "sum"
        ),
        Discount_Anomalies=("Discount_Anomaly", "sum")
    ).reset_index()

log("INVENTORY IQ - EXPLORATORY DATA ANALYSIS")

# Process both cleaned datasets
for file_name in [
    "cleaned_train.parquet",
    "cleaned_eval.parquet"
]:

    parquet = pq.ParquetFile(CLEAN_DIR / file_name)

    log(f"\nProcessing: {file_name}")

    processed = 0

    for batch in parquet.iter_batches(
        batch_size=100000,
        columns=columns
    ):

        df = batch.to_pandas()

        for name, keys in group_columns.items():
            results[name].append(
                summarize(df, keys)
            )

        processed += len(df)

        print(
            f"Processed {processed:,} rows",
            end="\r"
        )

    log(f"\nCompleted: {processed:,} rows")

# Combine batch summaries
tables = {}

for name, keys in group_columns.items():

    summary = pd.concat(
        results[name],
        ignore_index=True
    )

    summary = summary.groupby(
        keys,
        as_index=False,
        observed=True
    ).sum(numeric_only=True)

    summary["Average_Sales"] = (
        summary["Total_Sales"] /
        summary["Records"]
    )

    summary["Stockout_Rate_Pct"] = (
        summary["Stockout_Records"] /
        summary["Records"] * 100
    )

    summary["Average_Stockout_Hours"] = (
        summary["Total_Stockout_Hours"] /
        summary["Records"]
    )

    summary["Zero_Sales_Rate_Pct"] = (
        summary["Zero_Sales"] /
        summary["Records"] * 100
    )

    tables[name] = summary

    summary.to_csv(
        EDA_DIR / f"{name}_summary.csv",
        index=False
    )

# Overall business KPIs
daily = tables["daily"].sort_values("Date")

total_records = daily["Records"].sum()
total_sales = daily["Total_Sales"].sum()
stockouts = daily["Stockout_Records"].sum()
stockout_hours = daily["Total_Stockout_Hours"].sum()
zero_sales = daily["Zero_Sales"].sum()
zero_stockout = daily["Zero_Sales_With_Stockout"].sum()

assert total_records == 4850000

log("\nOVERALL BUSINESS KPIs")
log(f"Total records: {total_records:,}")
log(f"Total normalized sales: {total_sales:,.2f}")
log(f"Average normalized sales: {total_sales / total_records:.4f}")
log(f"Stockout records: {stockouts:,}")
log(f"Stockout rate: {stockouts / total_records * 100:.2f}%")
log(f"Total recorded stockout hours: {stockout_hours:,}")
log(f"Average stockout hours per record: {stockout_hours / total_records:.2f}")
log(f"Zero-sales records: {zero_sales:,}")
log(f"Zero sales with stockouts: {zero_stockout:,}")
log(f"Zero-sales stockout share: {zero_stockout / zero_sales * 100:.2f}%")

# Peak sales day
peak = daily.loc[daily["Total_Sales"].idxmax()]

log("\nPEAK SALES DAY")
log(f"Date: {peak['Date']}")
log(f"Normalized sales: {peak['Total_Sales']:,.2f}")

# Category analysis
category = tables["category"]

log("\nTOP 10 CATEGORIES BY NORMALIZED SALES")
log(category.nlargest(
    10, "Total_Sales"
).to_string(index=False))

log("\nTOP 10 CATEGORIES BY STOCKOUT RATE")
log(category.nlargest(
    10, "Stockout_Rate_Pct"
).to_string(index=False))

log("\nPROMOTION ANALYSIS")
log(tables["promotion"].to_string(index=False))

log("\nHOLIDAY ANALYSIS")
log(tables["holiday"].to_string(index=False))

log("\nSTOCKOUT SEVERITY")
log(tables["severity"].to_string(index=False))

log("\nDATASET SPLIT COMPARISON")
log(tables["split"].to_string(index=False))

# Save charts
def save_chart(filename):

    plt.tight_layout()

    plt.savefig(
        EDA_DIR / filename,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()

# Chart 1 - Daily normalized sales
plt.figure(figsize=(14, 5))

plt.plot(
    daily["Date"],
    daily["Total_Sales"],
    color=PURPLE,
    linewidth=2
)

plt.title("Daily Normalized Sales Trend")
plt.xlabel("Date")
plt.ylabel("Normalized Sales")

save_chart("01_daily_sales_trend.png")

# Chart 2 - Daily stockout rate
plt.figure(figsize=(14, 5))

plt.plot(
    daily["Date"],
    daily["Stockout_Rate_Pct"],
    color=PINK,
    linewidth=2
)

plt.title("Daily Stockout-Affected Record Rate")
plt.xlabel("Date")
plt.ylabel("Stockout Rate (%)")

save_chart("02_daily_stockout_trend.png")

# Chart 3 - Category sales
top = category.nlargest(
    10, "Total_Sales"
).sort_values("Total_Sales")

plt.figure(figsize=(10, 6))

plt.barh(
    top["Category_Level_1"].astype(str),
    top["Total_Sales"],
    color=PURPLE
)

plt.title("Top 10 Categories by Normalized Sales")
plt.xlabel("Normalized Sales")
plt.ylabel("Category ID")

save_chart("03_top_categories_sales.png")

# Chart 4 - Category stockouts
top = category.nlargest(
    10, "Stockout_Rate_Pct"
).sort_values("Stockout_Rate_Pct")

plt.figure(figsize=(10, 6))

plt.barh(
    top["Category_Level_1"].astype(str),
    top["Stockout_Rate_Pct"],
    color=PINK
)

plt.title("Top 10 Categories by Stockout Rate")
plt.xlabel("Stockout Rate (%)")
plt.ylabel("Category ID")

save_chart("04_category_stockouts.png")

# Chart 5 - City stockouts
city = tables["city"].sort_values(
    "Stockout_Rate_Pct"
)

plt.figure(figsize=(10, 7))

plt.barh(
    city["City_ID"].astype(str),
    city["Stockout_Rate_Pct"],
    color=DARK_PURPLE
)

plt.title("Stockout Rate by City")
plt.xlabel("Stockout Rate (%)")
plt.ylabel("City ID")

save_chart("05_city_stockouts.png")

# Chart 6 - Stockout severity
severity = tables["severity"].set_index(
    "Stockout_Severity"
).reindex(
    ["No Stockout", "Low", "Moderate", "High"]
).fillna(0)

plt.figure(figsize=(9, 5))

plt.bar(
    severity.index,
    severity["Records"],
    color=["#16A34A", "#EAB308", "#F97316", PINK]
)

plt.title("Stockout Severity Distribution")
plt.ylabel("Daily Records")
plt.ticklabel_format(style="plain", axis="y")

save_chart("06_stockout_severity.png")

# Chart 7 - Promotion comparison
promotion = tables["promotion"]

plt.figure(figsize=(8, 5))

plt.bar(
    promotion["Promotion_Flag"].astype(str),
    promotion["Average_Sales"],
    color=PURPLE
)

plt.title("Average Normalized Sales by Promotion Flag")
plt.xlabel("Promotion Flag")
plt.ylabel("Average Normalized Sales")

save_chart("07_promotion_comparison.png")

# Chart 8 - Zero sales and stockouts
plt.figure(figsize=(8, 5))

plt.bar(
    ["With Stockout", "Without Stockout"],
    [zero_stockout, zero_sales - zero_stockout],
    color=[PINK, PURPLE]
)

plt.title("Zero-Sales Records by Stockout Status")
plt.ylabel("Records")

save_chart("08_zero_sales_analysis.png")

# Save EDA report
report_path = EDA_DIR / "EDA_Report.txt"

report_path.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\n" + "=" * 60)
print("EXPLORATORY DATA ANALYSIS COMPLETED")
print(f"Results saved to: {EDA_DIR}")
print("=" * 60)
