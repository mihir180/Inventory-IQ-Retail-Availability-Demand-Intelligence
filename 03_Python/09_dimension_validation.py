from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[1]
CLEAN_DIR = BASE_DIR / "02_Cleaned_Data"
DOC_DIR = BASE_DIR / "07_Documentation"

con = duckdb.connect()

train = (CLEAN_DIR / "cleaned_train.parquet").as_posix()
evaluation = (CLEAN_DIR / "cleaned_eval.parquet").as_posix()

con.execute(f"""
    CREATE VIEW inventory AS
    SELECT *
    FROM read_parquet(['{train}', '{evaluation}'])
""")

queries = {

    "01 - Dataset Summary": """
        SELECT
            COUNT(*) AS Total_Records,
            COUNT(DISTINCT Date) AS Total_Dates,
            COUNT(DISTINCT Store_ID) AS Total_Stores,
            COUNT(DISTINCT Product_ID) AS Total_Products,
            COUNT(DISTINCT City_ID) AS Total_Cities
        FROM inventory
    """,

    "02 - Store Mapping Conflicts": """
        SELECT
            Store_ID,
            COUNT(DISTINCT City_ID) AS City_Count
        FROM inventory
        GROUP BY Store_ID
        HAVING COUNT(DISTINCT City_ID) > 1
    """,

    "03 - Product Mapping Conflicts": """
        SELECT
            Product_ID,
            COUNT(DISTINCT Category_Level_1) AS Level_1_Count,
            COUNT(DISTINCT Category_Level_2) AS Level_2_Count,
            COUNT(DISTINCT Category_Level_3) AS Level_3_Count,
            COUNT(DISTINCT Management_Group_ID) AS Group_Count
        FROM inventory
        GROUP BY Product_ID
        HAVING
            Level_1_Count > 1
            OR Level_2_Count > 1
            OR Level_3_Count > 1
            OR Group_Count > 1
    """,

    "04 - Duplicate Fact Keys": """
        SELECT COUNT(*) AS Duplicate_Key_Groups
        FROM (
            SELECT
                Date,
                City_ID,
                Store_ID,
                Product_ID
            FROM inventory
            GROUP BY
                Date,
                City_ID,
                Store_ID,
                Product_ID
            HAVING COUNT(*) > 1
        )
    """,

    "05 - Missing Dimension Keys": """
        SELECT
            COUNT(*) FILTER (
                WHERE Date IS NULL
            ) AS Missing_Dates,

            COUNT(*) FILTER (
                WHERE Store_ID IS NULL
            ) AS Missing_Stores,

            COUNT(*) FILTER (
                WHERE Product_ID IS NULL
            ) AS Missing_Products,

            COUNT(*) FILTER (
                WHERE City_ID IS NULL
            ) AS Missing_Cities,

            COUNT(*) FILTER (
                WHERE Category_Level_1 IS NULL
                OR Category_Level_2 IS NULL
                OR Category_Level_3 IS NULL
                OR Management_Group_ID IS NULL
            ) AS Missing_Product_Attributes

        FROM inventory
    """,

    "06 - Store Product Coverage": """
        SELECT
            COUNT(*) AS Store_Product_Combinations,
            MIN(Observed_Days) AS Minimum_Days,
            MAX(Observed_Days) AS Maximum_Days,
            COUNT(*) FILTER (
                WHERE Observed_Days = 97
            ) AS Complete_Series
        FROM (
            SELECT
                City_ID,
                Store_ID,
                Product_ID,
                COUNT(DISTINCT Date) AS Observed_Days
            FROM inventory
            GROUP BY City_ID, Store_ID, Product_ID
        )
    """,

    "07 - Daily Record Consistency": """
        SELECT
            MIN(Daily_Records) AS Minimum_Records,
            MAX(Daily_Records) AS Maximum_Records,
            COUNT(*) AS Total_Days
        FROM (
            SELECT
                Date,
                COUNT(*) AS Daily_Records
            FROM inventory
            GROUP BY Date
        )
    """
}

report = ["INVENTORY IQ - DIMENSION VALIDATION"]

for name, query in queries.items():

    result = con.execute(query).df()

    section = (
        "\n" + "=" * 60
        + "\n" + name
        + "\n" + "=" * 60
    )

    output = (
        result.to_string(index=False)
        if not result.empty
        else "No conflicts found."
    )

    print(section)
    print(output)

    report.append(section)
    report.append(output)

report_path = DOC_DIR / "Dimension_Validation_Report.txt"

report_path.write_text(
    "\n".join(report),
    encoding="utf-8"
)

con.close()

print("\nDIMENSION VALIDATION COMPLETED")
print(f"Report saved to: {report_path}")
