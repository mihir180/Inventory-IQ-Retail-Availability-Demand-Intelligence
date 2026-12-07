from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "01_Raw_Data"
DOC_DIR = BASE_DIR / "07_Documentation"

DOC_DIR.mkdir(exist_ok=True)

report = []

def log(message):
    print(message)
    report.append(str(message))

def validate_dataset(file_name):

    path = RAW_DIR / file_name
    parquet = pq.ParquetFile(path)

    log("\n" + "=" * 60)
    log(f"VALIDATING: {file_name}")
    log("=" * 60)

    log(f"Total rows: {parquet.metadata.num_rows:,}")
    log(f"Total columns: {len(parquet.schema_arrow.names)}")

    # Check missing values in all columns
    missing = dict.fromkeys(parquet.schema_arrow.names, 0)

    for batch in parquet.iter_batches(batch_size=100000):
        for i, column in enumerate(batch.schema.names):
            missing[column] += batch.column(i).null_count

    log("\nMISSING VALUES")
    for column, count in missing.items():
        percentage = count / parquet.metadata.num_rows * 100
        log(f"{column}: {count:,} ({percentage:.2f}%)")

    # Load scalar columns for detailed validation
    columns = [
        "dt",
        "city_id",
        "store_id",
        "product_id",
        "first_category_id",
        "sale_amount",
        "discount",
        "stock_hour6_22_cnt"
    ]

    df = pd.read_parquet(path, columns=columns)

    log("\nDATE RANGE")
    dates = pd.to_datetime(df["dt"], errors="coerce")

    log(f"Start date: {dates.min()}")
    log(f"End date: {dates.max()}")
    log(f"Invalid or missing dates: {dates.isna().sum():,}")

    log("\nRETAIL NETWORK")
    log(f"Unique cities: {df['city_id'].nunique():,}")
    log(f"Unique stores: {df['store_id'].nunique():,}")
    log(f"Unique products: {df['product_id'].nunique():,}")
    log(f"Primary categories: {df['first_category_id'].nunique():,}")

    # Check duplicate business keys
    log("\nDUPLICATE KEY CHECK")

    key = ["dt", "city_id", "store_id", "product_id"]

    duplicates = df.duplicated(subset=key).sum()

    log(f"Duplicate key occurrences: {duplicates:,}")

    # Sales validation
    log("\nSALES VALIDATION")
    log(f"Minimum sales: {df['sale_amount'].min()}")
    log(f"Maximum sales: {df['sale_amount'].max()}")
    log(f"Negative sales records: {(df['sale_amount'] < 0).sum():,}")
    log(f"Zero sales records: {(df['sale_amount'] == 0).sum():,}")

    # Discount validation
    log("\nDISCOUNT VALIDATION")
    log(f"Minimum discount: {df['discount'].min()}")
    log(f"Maximum discount: {df['discount'].max()}")
    log(f"Negative discount values: {(df['discount'] < 0).sum():,}")

    # Stockout validation
    log("\nSTOCKOUT VALIDATION")

    stockout = df["stock_hour6_22_cnt"]

    log(f"Minimum stockout hours: {stockout.min()}")
    log(f"Maximum stockout hours: {stockout.max()}")
    log(f"Negative stockout hours: {(stockout < 0).sum():,}")
    log(f"Records with stockouts: {(stockout > 0).sum():,}")
    log(f"Records without stockouts: {(stockout == 0).sum():,}")

    del df

log("INVENTORY IQ - DATA QUALITY REPORT")

validate_dataset("train.parquet")
validate_dataset("eval.parquet")

report_path = DOC_DIR / "Data_Quality_Report.txt"

report_path.write_text("\n".join(report), encoding="utf-8")

print("\n" + "=" * 60)
print("DATA QUALITY VALIDATION COMPLETED")
print(f"Report saved to: {report_path}")
print("=" * 60)
