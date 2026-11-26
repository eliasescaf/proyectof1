from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BRONZE_ROOT = PROJECT_ROOT / "data" / "bronze"

endpoints = ["drivers", "laps", "intervals", "weather", "pit", "stints", "car_data"]

con = duckdb.connect()
try:
    for ep in endpoints:
        patron = str(BRONZE_ROOT / f"endpoint={ep}" / "**" / "*.ndjson")
        try:
            print(f"\n=== {ep} ===")
            filas = con.sql(f"DESCRIBE SELECT payload from read_ndjson('{patron}') LIMIT 1").fetchall()
            for nombre, tipo, *_ in filas:
                print(f"{nombre:30} {tipo}")
        except Exception as e:
            print(f" (sin datos o error: {e}")
        
finally:
    con.close()
