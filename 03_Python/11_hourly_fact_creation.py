from pathlib import Path

import duckdb

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "01_Raw_Data"
DOC_DIR = BASE_DIR / "07_Documentation"

MODEL_DIR = (
    BASE_DIR / "05_PowerBI" / "01_Data_Model"
)

MODEL_DIR.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()

con.execute("SET memory_limit = '2GB'")
con.execute("SET threads = 2")

temp_dir = MODEL_DIR / "_duckdb_temp"
temp_dir.mkdir(exist_ok=True)

temp_path = temp_dir.as_posix().replace("'", "''")

con.execute(f"SET temp_directory = '{temp_path}'")

con.execute("""
    CREATE TABLE hourly_aggregated (
        Date DATE,
        City_ID INTEGER,
        Category_Level_1 INTEGER,
        Hour INTEGER,
        Hourly_Normalized_Sales DOUBLE,
        Stockout_Observations BIGINT,
        Total_Observations BIGINT
    )
""")

report = []

def log(message):
    print(message)
    report.append(str(message))


log("INVENTORY IQ - HOURLY FACT CREATION")

for file_name in ["train.parquet", "eval.parquet"]:

    file_path = (
        (RAW_DIR / file_name)
        .as_posix()
        .replace("'", "''")
    )

    log(f"\nProcessing: {file_name}")

    for hour in range(24):

        # DuckDB list indexing starts at 1
        list_index = hour + 1

        con.execute(f"""
            INSERT INTO hourly_aggregated

            SELECT
                CAST(dt AS DATE) AS Date,
                city_id AS City_ID,
                first_category_id AS Category_Level_1,

                {hour} AS Hour,

                SUM(
                    CAST(
                        hours_sale[{list_index}]
                        AS DOUBLE
                    )
                ) AS Hourly_Normalized_Sales,

                SUM(
                    CASE
                        WHEN hours_stock_status[{list_index}] = 1
                            THEN 1
                        ELSE 0
                    END
                ) AS Stockout_Observations,

                COUNT(*) AS Total_Observations

            FROM read_parquet('{file_path}')

            GROUP BY
                CAST(dt AS DATE),
                city_id,
                first_category_id
        """)

        log(f"Hour {hour:02d}:00 completed")


output_file = MODEL_DIR / "Fact_Hourly.parquet"

output_path = (
    output_file.as_posix().replace("'", "''")
)

con.execute(f"""
    COPY (

        SELECT
            Date,
            City_ID,
            Category_Level_1,
            Hour,

            SUM(Hourly_Normalized_Sales)
                AS Hourly_Normalized_Sales,

            SUM(Stockout_Observations)::BIGINT
                AS Stockout_Observations,

            SUM(Total_Observations)::BIGINT
                AS Total_Observations

        FROM hourly_aggregated

        GROUP BY
            Date,
            City_ID,
            Category_Level_1,
            Hour

        ORDER BY
            Date,
            City_ID,
            Category_Level_1,
            Hour

    )

    TO '{output_path}'
    (FORMAT PARQUET, COMPRESSION SNAPPY)
""")

log("\n" + "=" * 60)
log("HOURLY FACT VALIDATION")

result = con.execute(f"""
    SELECT
        COUNT(*) AS Aggregated_Rows,

        SUM(Total_Observations)
            AS Total_Hourly_Observations,

        ROUND(SUM(Hourly_Normalized_Sales), 2)
            AS Total_Normalized_Sales,

        SUM(Stockout_Observations) FILTER (
            WHERE Hour BETWEEN 6 AND 21
        ) AS Business_Window_Stockout_Hours

    FROM read_parquet('{output_path}')
""").fetchone()

rows, observations, sales, stockout_hours = result

log(f"Aggregated rows: {rows:,}")
log(f"Total hourly observations: {observations:,}")
log(f"Total normalized sales: {sales:,.2f}")
log(f"Business window stockout hours: {stockout_hours:,}")

reduction = (
    1 - rows / observations
) * 100

log(f"Row count reduction: {reduction:.2f}%")

assert observations == 116400000
assert stockout_hours == 15325567
assert abs(sales - 4911229.31) < 0.10

log("Reconciliation status: PASSED")

size_mb = output_file.stat().st_size / (1024 ** 2)

log(f"File size: {size_mb:.3f} MB")

con.close()

report_path = DOC_DIR / "Hourly_Fact_Report.txt"

report_path.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nHOURLY FACT CREATION COMPLETED")
print(f"Report saved to: {report_path}")
