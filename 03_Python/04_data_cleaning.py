from pathlib import Path
import pandas as pd
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "01_Raw_Data"
CLEAN_DIR = BASE_DIR / "02_Cleaned_Data"
DOC_DIR = BASE_DIR / "07_Documentation"

CLEAN_DIR.mkdir(exist_ok=True)

report = []

def log(message):
    print(message)
    report.append(str(message))

def clean_dataset(file_name, output_name, split):

    source = RAW_DIR / file_name
    destination = CLEAN_DIR / output_name

    parquet = pq.ParquetFile(source)

    # Select daily analytical columns
    columns = [
        col for col in parquet.schema_arrow.names
        if col not in ["hours_sale", "hours_stock_status"]
    ]

    writer = None
    total_rows = 0
    total_anomalies = 0

    log(f"\nProcessing {file_name}")

    try:
        for batch in parquet.iter_batches(
            batch_size=100000,
            columns=columns
        ):

            df = batch.to_pandas()

            # Convert date column
            df["dt"] = pd.to_datetime(
                df["dt"], errors="raise"
            ).dt.normalize()

            # Rename columns
            df = df.rename(columns={
                "dt": "Date",
                "city_id": "City_ID",
                "store_id": "Store_ID",
                "product_id": "Product_ID",
                "management_group_id": "Management_Group_ID",
                "first_category_id": "Category_Level_1",
                "second_category_id": "Category_Level_2",
                "third_category_id": "Category_Level_3",
                "sale_amount": "Normalized_Sales",
                "stock_hour6_22_cnt": "Stockout_Hours",
                "discount": "Discount_Raw",
                "holiday_flag": "Holiday_Flag",
                "activity_flag": "Promotion_Flag",
                "precpt": "Precipitation",
                "avg_temperature": "Avg_Temperature",
                "avg_humidity": "Avg_Humidity",
                "avg_wind_level": "Avg_Wind_Level"
            })

            # Identify unusual discount values
            df["Discount_Anomaly"] = (
                (df["Discount_Raw"] > 1) |
                (df["Discount_Raw"] < 0)
            ).astype("int8")

            # Identify stockout records
            df["Stockout_Flag"] = (
                df["Stockout_Hours"] > 0
            ).astype("int8")

            # Identify zero-sales records
            df["Zero_Sales_Flag"] = (
                df["Normalized_Sales"] == 0
            ).astype("int8")

            # Identify zero sales with stockouts
            df["Zero_Sales_With_Stockout"] = (
                (df["Zero_Sales_Flag"] == 1) &
                (df["Stockout_Flag"] == 1)
            ).astype("int8")

            # Stockout duration classification
            df["Stockout_Severity"] = np.select(
                [
                    df["Stockout_Hours"] == 0,
                    df["Stockout_Hours"] <= 4,
                    df["Stockout_Hours"] <= 8
                ],
                [
                    "No Stockout",
                    "Low",
                    "Moderate"
                ],
                default="High"
            )

            # Preserve original dataset split
            df["Dataset_Split"] = split

            total_rows += len(df)
            total_anomalies += int(
                df["Discount_Anomaly"].sum()
            )

            table = pa.Table.from_pandas(
                df, preserve_index=False
            )

            if writer is None:
                writer = pq.ParquetWriter(
                    destination,
                    table.schema,
                    compression="snappy"
                )

            writer.write_table(table)

            print(f"Processed {total_rows:,} rows", end="\r")

    finally:
        if writer is not None:
            writer.close()

    log(f"\nSource rows: {parquet.metadata.num_rows:,}")
    log(f"Processed rows: {total_rows:,}")
    log(f"Flagged discount records: {total_anomalies:,}")

    # Verify saved file
    cleaned = pq.ParquetFile(destination)

    log(f"Saved rows: {cleaned.metadata.num_rows:,}")
    log(f"Final columns: {len(cleaned.schema_arrow.names)}")

    assert cleaned.metadata.num_rows == parquet.metadata.num_rows

    log("Row count validation: PASSED")
    log(f"Saved file: {destination.name}")


log("INVENTORY IQ - DATA CLEANING REPORT")

clean_dataset(
    "train.parquet",
    "cleaned_train.parquet",
    "Train"
)

clean_dataset(
    "eval.parquet",
    "cleaned_eval.parquet",
    "Evaluation"
)

report_path = DOC_DIR / "Data_Cleaning_Report.txt"

report_path.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nDATA CLEANING COMPLETED")
print(f"Report saved to: {report_path}")
