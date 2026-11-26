import duckdb
from pathlib import Path

con = duckdb.connect()
sql = Path("notebooks/datos.sql").read_text()

try:
    con.sql(sql).show()
finally:
    con.close()