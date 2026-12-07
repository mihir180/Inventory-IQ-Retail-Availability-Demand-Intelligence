from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[1]
SQL_DIR = BASE_DIR / "04_SQL"

OUTPUT_DIR = (
    BASE_DIR / "07_Documentation" / "SQL_Results"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

db_path = SQL_DIR / "inventory_iq.duckdb"

con = duckdb.connect(str(db_path), read_only=True)

con.execute("SET memory_limit = '2GB'")
con.execute("SET threads = 2")

report = []

def log(message):
    print(message)
    report.append(str(message))

log("INVENTORY IQ - SQL BUSINESS ANALYSIS")

sql_files = sorted(SQL_DIR.rglob("*.sql"))

successful = 0
failed = 0

try:

    for sql_file in sql_files:

        log("\n" + "=" * 70)
        log(f"QUERY: {sql_file.stem}")
        log("=" * 70)

        try:

            query = sql_file.read_text(
                encoding="utf-8-sig"
            )

            result = con.execute(query).df()

            output_file = (
                OUTPUT_DIR / f"{sql_file.stem}.csv"
            )

            result.to_csv(
                output_file,
                index=False
            )

            log(result.to_string(index=False))

            log(f"\nReturned rows: {len(result):,}")
            log(f"Saved: {output_file.name}")
            log("Status: SUCCESS")

            successful += 1

        except Exception as error:

            log(f"Status: FAILED")
            log(f"Error: {error}")

            failed += 1

finally:

    con.close()

log("\n" + "=" * 70)
log("SQL EXECUTION SUMMARY")
log("=" * 70)

log(f"Total queries: {len(sql_files)}")
log(f"Successful queries: {successful}")
log(f"Failed queries: {failed}")

report_path = OUTPUT_DIR / "SQL_Analysis_Report.txt"

report_path.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print(f"\nReport saved to: {report_path}")

if failed:
    raise SystemExit(1)

print("SQL BUSINESS ANALYSIS COMPLETED")
