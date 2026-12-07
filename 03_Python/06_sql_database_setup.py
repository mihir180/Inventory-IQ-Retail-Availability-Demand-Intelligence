from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[1]
CLEAN_DIR = BASE_DIR / "02_Cleaned_Data"
SQL_DIR = BASE_DIR / "04_SQL"

SQL_DIR.mkdir(exist_ok=True)

db_path = SQL_DIR / "inventory_iq.duckdb"

con = duckdb.connect(str(db_path))

# Limit resource usage
con.execute("SET memory_limit = '2GB'")
con.execute("SET threads = 2")

train_path = (
    CLEAN_DIR / "cleaned_train.parquet"
).as_posix().replace("'", "''")

eval_path = (
    CLEAN_DIR / "cleaned_eval.parquet"
).as_posix().replace("'", "''")

# Create the main analytical view
con.execute(f"""
CREATE OR REPLACE VIEW inventory_daily AS

SELECT *
FROM read_parquet('{train_path}')

UNION ALL

SELECT *
FROM read_parquet('{eval_path}')
""")

print("=" * 60)
print("INVENTORY IQ - SQL DATABASE SETUP")
print("=" * 60)

# Verify row count
count = con.execute("""
SELECT COUNT(*)
FROM inventory_daily
""").fetchone()[0]

print(f"\nTotal records: {count:,}")

assert count == 4850000

# Verify dataset splits
print("\nDATASET SPLIT")

print(con.execute("""
SELECT
    Dataset_Split,
    COUNT(*) AS Records
FROM inventory_daily
GROUP BY Dataset_Split
ORDER BY Dataset_Split
""").df().to_string(index=False))

# Inspect table structure
print("\nTABLE STRUCTURE")

print(con.execute("""
DESCRIBE inventory_daily
""").df().to_string(index=False))

# Verify core business KPIs
print("\nBUSINESS KPI VERIFICATION")

print(con.execute("""
SELECT
    COUNT(*) AS Total_Records,
    COUNT(DISTINCT Store_ID) AS Total_Stores,
    COUNT(DISTINCT Product_ID) AS Total_Products,
    COUNT(DISTINCT City_ID) AS Total_Cities,
    ROUND(SUM(Normalized_Sales), 2)
        AS Total_Normalized_Sales,
    SUM(Stockout_Flag) AS Stockout_Records,
    ROUND(AVG(Stockout_Flag) * 100, 2)
        AS Stockout_Rate_Pct
FROM inventory_daily
""").df().to_string(index=False))

con.close()

print("\nSQL DATABASE SETUP COMPLETED")
print(f"Database saved to: {db_path}")
