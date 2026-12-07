from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
import pyarrow.compute as pc

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "01_Raw_Data"
DOC_DIR = BASE_DIR / "07_Documentation"

report = []

def log(message):
    print(message)
    report.append(str(message))

def validate(file_name):

    path = RAW_DIR / file_name
    parquet = pq.ParquetFile(path)

    log("\n" + "=" * 60)
    log(f"ADVANCED VALIDATION: {file_name}")
    log("=" * 60)

    # Investigate unusual discounts
    columns = [
        "dt",
        "store_id",
        "product_id",
        "discount",
        "sale_amount",
        "stock_hour6_22_cnt"
    ]

    df = pd.read_parquet(path, columns=columns)

    unusual = df[df["discount"] > 1]

    log("\nDISCOUNT INVESTIGATION")
    log(f"Discount values above 1: {len(unusual):,}")
    log(f"Percentage: {len(unusual) / len(df) * 100:.6f}%")

    log("\nSample unusual records:")
    log(unusual.head(10).to_string(index=False))

    log("\nDISCOUNT DISTRIBUTION")
    log(df["discount"].describe().to_string())

    # Investigate zero sales and stockouts
    log("\nZERO SALES INVESTIGATION")

    zero_sales = df["sale_amount"] == 0
    stockout = df["stock_hour6_22_cnt"] > 0

    log(f"Zero sales with stockouts: {(zero_sales & stockout).sum():,}")
    log(f"Zero sales without stockouts: {(zero_sales & ~stockout).sum():,}")

    del df

    # Validate hourly arrays in batches
    sales_lengths = {}
    stock_lengths = {}
    negative_hourly_sales = 0
    missing_hourly_sales = 0
    missing_hourly_status = 0
    stock_status_values = set()

    for batch in parquet.iter_batches(
        batch_size=50000,
        columns=["hours_sale", "hours_stock_status"]
    ):

        sales = batch.column(0)
        status = batch.column(1)

        for item in pc.value_counts(
            pc.list_value_length(sales)
        ).to_pylist():

            length = item["values"]
            sales_lengths[length] = (
                sales_lengths.get(length, 0) + item["counts"]
            )

        for item in pc.value_counts(
            pc.list_value_length(status)
        ).to_pylist():

            length = item["values"]
            stock_lengths[length] = (
                stock_lengths.get(length, 0) + item["counts"]
            )

        flat_sales = pc.list_flatten(sales)
        flat_status = pc.list_flatten(status)

        negative_hourly_sales += (
            pc.sum(pc.less(flat_sales, 0)).as_py() or 0
        )

        missing_hourly_sales += flat_sales.null_count
        missing_hourly_status += flat_status.null_count

        stock_status_values.update(
            pc.unique(flat_status).to_pylist()
        )

    log("\nHOURLY DATA VALIDATION")
    log(f"Hourly sales array lengths: {sales_lengths}")
    log(f"Hourly stock array lengths: {stock_lengths}")
    log(f"Negative hourly sales: {negative_hourly_sales:,}")
    log(f"Missing hourly sales: {missing_hourly_sales:,}")
    log(f"Missing hourly stock status: {missing_hourly_status:,}")
    log(f"Unique stock status values: {stock_status_values}")

    # Validate category mappings
    products = pd.read_parquet(
        path,
        columns=[
            "product_id",
            "first_category_id",
            "second_category_id",
            "third_category_id"
        ]
    ).drop_duplicates()

    log("\nPRODUCT CATEGORY CONSISTENCY")

    for column in [
        "first_category_id",
        "second_category_id",
        "third_category_id"
    ]:

        mapping = products.groupby("product_id")[column].nunique()

        log(f"Products with multiple {column}: {(mapping > 1).sum():,}")

    del products

log("INVENTORY IQ - ADVANCED VALIDATION REPORT")

validate("train.parquet")
validate("eval.parquet")

report_path = DOC_DIR / "Advanced_Validation_Report.txt"

report_path.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nADVANCED VALIDATION COMPLETED")
print(f"Report saved to: {report_path}")
