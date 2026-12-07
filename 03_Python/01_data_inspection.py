from pathlib import Path
import pyarrow.parquet as pq

# Project directory
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "01_Raw_Data"

# Dataset paths
train_path = RAW_DIR / "train.parquet"
eval_path = RAW_DIR / "eval.parquet"

# Read dataset metadata
train = pq.ParquetFile(train_path)
evaluation = pq.ParquetFile(eval_path)

print("=" * 60)
print("INVENTORY IQ - DATASET INSPECTION")
print("=" * 60)

print("\nTRAIN DATASET")
print("Rows:", train.metadata.num_rows)
print("Columns:", len(train.schema_arrow.names))

print("\nEVALUATION DATASET")
print("Rows:", evaluation.metadata.num_rows)
print("Columns:", len(evaluation.schema_arrow.names))

print("\nTOTAL RECORDS")
print(train.metadata.num_rows + evaluation.metadata.num_rows)

print("\nCOLUMN NAMES")
for i, column in enumerate(train.schema_arrow.names, 1):
    print(i, column)

print("\nDATA TYPES")
print(train.schema_arrow)

print("\nFIRST 5 RECORDS")
sample = next(train.iter_batches(batch_size=5))
print(sample.to_pandas().to_string(index=False))

print("\nSCHEMA MATCH")
print(train.schema_arrow.equals(evaluation.schema_arrow))

print("\nINSPECTION COMPLETED")
