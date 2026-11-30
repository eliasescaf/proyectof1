from pathlib import Path

import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "f1_analytics" / "dev.duckdb"

def _query(sql: str, params: list | None = None)-> pd.DataFrame:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"No existe {DB_PATH}. Corre uv run dbt build primero")

    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        return con.execute(sql, params or []).df()
    finally:
        con.close()

def load_laps(
    session_key: int
)->pd.DataFrame:
    return _query("""
    SELECT * from fct_laps
    WHERE session_key = ?
    """, [session_key])

def load_race_gaps(
    session_key: int
)->pd.DataFrame:
    return _query("""
        SELECT * FROM fct_race_gaps
        WHERE session_key = ?
    """, [session_key])

def load_drivers(
    session_key: int
)->pd.DataFrame:
    return _query("""
        SELECT * FROM dim_drivers
        WHERE session_key = ?
    """, [session_key])

def load_stints(
    session_key: int
)->pd.DataFrame:
    return _query("""
        SELECT * FROM fct_stints
        WHERE session_key = ?
    """, [session_key])

def load_car_data(
    session_key: int, 
    driver_number: int
)->pd.DataFrame:
    return _query("""
    SELECT * FROM fct_car_data
    WHERE session_key = ?
    AND driver_number = ?""", [session_key, driver_number])
