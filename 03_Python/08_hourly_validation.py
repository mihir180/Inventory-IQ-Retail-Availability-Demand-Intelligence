from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "01_Raw_Data"

sales = np.zeros(24)
stockouts = np.zeros(24)
records = 0

for filename in ["train.parquet", "eval.parquet"]:

    parquet_file = pq.ParquetFile(RAW_DIR / filename)

    for batch in parquet_file.iter_batches(
        batch_size=50000,
        columns=["hours_sale", "hours_stock_status"]
    ):
        data = batch.to_pandas()

        hourly_sales = np.stack(data["hours_sale"])
        hourly_status = np.stack(data["hours_stock_status"])

        sales += hourly_sales.sum(axis=0)
        stockouts += (hourly_status == 1).sum(axis=0)

        records += len(data)

result = pd.DataFrame({
    "Hour": range(24),
    "Average_Hourly_Sales": sales / records,
    "Hourly_Stockout_Rate_Pct": stockouts / records * 100
})

print("\nHOURLY KPI VALIDATION\n")
print(result.round(4).to_string(index=False))

print("\nTotal Records:", f"{records:,}")

print(
    "Peak Sales Hour:",
    f"{int(result['Average_Hourly_Sales'].idxmax()):02d}:00"
)

print(
    "Peak Stockout Hour:",
    f"{int(result['Hourly_Stockout_Rate_Pct'].idxmax()):02d}:00"
)