from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[1]
SQL_DIR = BASE_DIR / "04_SQL"
DOC_DIR = BASE_DIR / "07_Documentation"

MODEL_DIR = (
    BASE_DIR / "05_PowerBI" / "01_Data_Model"
)

MODEL_DIR.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(
    str(SQL_DIR / "inventory_iq.duckdb"),
    read_only=True
)

con.execute("SET memory_limit = '2GB'")
con.execute("SET threads = 2")

report = []

def log(message):
    print(message)
    report.append(str(message))


tables = {

    "Dim_Date": """
        SELECT DISTINCT
            CAST(Date AS DATE) AS Date,
            YEAR(Date) AS Year,
            MONTH(Date) AS Month_Number,
            MONTHNAME(Date) AS Month_Name,
            QUARTER(Date) AS Quarter,
            WEEK(Date) AS Week_Number,
            DAY(Date) AS Day_Of_Month,
            ISODOW(Date) AS Day_Of_Week,
            DAYNAME(Date) AS Day_Name,
            STRFTIME(Date, '%Y-%m') AS Year_Month,

            CASE
                WHEN ISODOW(Date) IN (6, 7)
                    THEN 'Weekend'
                ELSE 'Weekday'
            END AS Day_Type

        FROM inventory_daily

        ORDER BY Date
    """,

    "Dim_Product": """
        SELECT DISTINCT
            Product_ID,

            CONCAT('Product ', Product_ID)
                AS Product_Name,

            Management_Group_ID,
            Category_Level_1,
            Category_Level_2,
            Category_Level_3,

            CONCAT('Category ', Category_Level_1)
                AS Primary_Category_Name

        FROM inventory_daily

        ORDER BY Product_ID
    """,

    "Dim_Store": """
        SELECT DISTINCT
            Store_ID,

            CONCAT('Store ', Store_ID)
                AS Store_Name,

            City_ID

        FROM inventory_daily

        ORDER BY Store_ID
    """,

    "Dim_City": """
        SELECT DISTINCT
            City_ID,

            CONCAT('City ', City_ID)
                AS City_Name

        FROM inventory_daily

        ORDER BY City_ID
    """,

    "Dim_Category": """
        SELECT DISTINCT
            Category_Level_1,

            CONCAT('Category ', Category_Level_1)
                AS Category_Name

        FROM inventory_daily

        ORDER BY Category_Level_1
    """,

    "Dim_Hour": """
        SELECT
            Hour,

            LPAD(CAST(Hour AS VARCHAR), 2, '0')
                || ':00' AS Hour_Label,

            CASE
                WHEN Hour BETWEEN 6 AND 11
                    THEN 'Morning'
                WHEN Hour BETWEEN 12 AND 16
                    THEN 'Afternoon'
                WHEN Hour BETWEEN 17 AND 21
                    THEN 'Evening'
                ELSE 'Night'
            END AS Day_Part,

            CASE
                WHEN Hour BETWEEN 6 AND 21
                    THEN 1
                ELSE 0
            END AS Business_Hour_Flag

        FROM RANGE(24) AS t(Hour)

        ORDER BY Hour
    """,

    "Fact_Daily": """
        SELECT
            CAST(Date AS DATE) AS Date,
            City_ID,
            Store_ID,
            Product_ID,
            Category_Level_1,

            Normalized_Sales,
            Stockout_Hours,
            Stockout_Flag,
            Stockout_Severity,

            Zero_Sales_Flag,
            Zero_Sales_With_Stockout,

            Discount_Raw,
            Discount_Anomaly,

            Promotion_Flag,
            Holiday_Flag,

            Precipitation,
            Avg_Temperature,
            Avg_Humidity,
            Avg_Wind_Level,

            Dataset_Split

        FROM inventory_daily
    """
}


expected_rows = {
    "Dim_Date": 97,
    "Dim_Product": 865,
    "Dim_Store": 898,
    "Dim_City": 18,
    "Dim_Category": 32,
    "Dim_Hour": 24,
    "Fact_Daily": 4850000
}

log("INVENTORY IQ - POWER BI MODEL SETUP")

for table_name, query in tables.items():

    log("\n" + "=" * 60)
    log(f"CREATING: {table_name}")

    output_file = MODEL_DIR / f"{table_name}.parquet"

    output_path = (
        output_file.as_posix().replace("'", "''")
    )

    con.execute(f"""
        COPY ({query})
        TO '{output_path}'
        (FORMAT PARQUET, COMPRESSION SNAPPY)
    """)

    row_count = con.execute(f"""
        SELECT COUNT(*)
        FROM read_parquet('{output_path}')
    """).fetchone()[0]

    size_mb = output_file.stat().st_size / (1024 ** 2)

    log(f"Rows: {row_count:,}")
    log(f"File size: {size_mb:.3f} MB")

    assert row_count == expected_rows[table_name], (
        f"Unexpected row count: {table_name}"
    )

    log("Status: PASSED")


log("\n" + "=" * 60)
log("FACT TABLE KPI VERIFICATION")

fact_path = (
    (MODEL_DIR / "Fact_Daily.parquet")
    .as_posix()
    .replace("'", "''")
)

result = con.execute(f"""
    SELECT
        COUNT(*) AS Total_Records,

        ROUND(SUM(Normalized_Sales), 2)
            AS Total_Normalized_Sales,

        SUM(Stockout_Flag)
            AS Stockout_Records,

        SUM(Stockout_Hours)
            AS Total_Stockout_Hours,

        ROUND(AVG(Stockout_Flag) * 100, 2)
            AS Stockout_Rate_Pct

    FROM read_parquet('{fact_path}')
""").df()

log(result.to_string(index=False))

con.close()

report_path = DOC_DIR / "PowerBI_Model_Report.txt"

report_path.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nPOWER BI MODEL SETUP COMPLETED")
print(f"Report saved to: {report_path}")
