import json
from datetime import datetime
from pathlib import Path

import duckdb

from f1_telemetry_platform.transform import clean
from f1_telemetry_platform.transform.clean import clean_endpoint_to_silver

def test_clean_laps_deduplicated(tmp_path):
    bronze_dir = tmp_path / "bronze" / "endpoint=laps" / "session_key=11291" / "ingest_date=2026-11-17"
    bronze_dir.mkdir(parents=True, exist_ok=True)
    bronze_file = bronze_dir / "fake.ndjson"

    def make_record(lap_number, lap_duration, ingested_at):
        return {
            "payload": {
                "meeting_key": "1",
                "session_key": 11291,
                "driver_number": 41,
                "lap_number": lap_number,
                "date_start": "2026-07-05T15:00:00.000Z",
                "lap_duration": lap_duration,
                "duration_sector_1": 35.19,
                "duration_sector_2": 35.19,
                "duration_sector_3": 35.19,
                "is_pit_out_lap": False
            }, 
            "meta": {
                "endpoint": "laps",
                "session_key": 11291,
                "ingested_at": ingested_at,
            }
        }
    
    registros = [
        make_record(1, 70.2, "2026-07-17T19:00:00.000Z"),
        make_record(1, 67.4, "2026-07-17T19:00:05.000Z"),
        make_record(2, 69.7, "2026-07-17T19:10:00.000Z")
    ]

    bronze_file.write_text("\n".join(json.dumps(r) for r in registros) + "\n", encoding="utf-8")
    silver_path = clean_endpoint_to_silver("laps", 11291, bronze_root=tmp_path / "bronze", silver_root=tmp_path / "silver")

    assert silver_path.exists()
    assert silver_path.suffix == ".parquet"

    con = duckdb.connect()
    try:
        filas = con.execute(
            f"SELECT lap_number, lap_duration FROM '{silver_path}' ORDER BY lap_number").fetchall()
    finally:
        con.close()
    
    assert len(filas) == 2
    assert filas[0] == (1, 67.4)
    assert filas[1] == (2, 69.7)


def test_clean_intervals_deduplicated(tmp_path):
    bronze_dir = tmp_path / "bronze" / "endpoint=intervals" / "session_key=11291" / "ingest_date=2026-11-17"
    bronze_dir.mkdir(parents=True, exist_ok=True)
    bronze_file = bronze_dir / "fake.ndjson"

    def make_record(gap_to_leader, interval, ingested_at, date):
        return {
            "payload": {
                "meeting_key": 1,
                "session_key": 11291,
                "driver_number": 41,
                "date": date,
                "gap_to_leader": gap_to_leader,
                "interval": interval
            }, 
            "meta": {
                "endpoint": "intervals",
                "session_key": 11291,
                "ingested_at": ingested_at,
            }
        }
    
    registros = [
        make_record('12', 'A3', "2026-07-17T19:00:00.000Z", "2026-07-05T15:00:00.000Z"),
        make_record('12', 'B5', "2026-07-17T19:00:05.000Z", "2026-07-05T15:00:00.000Z"),
        make_record('13', 'C4', "2026-07-17T19:10:00.000Z", "2026-07-05T15:05:00.000Z")
    ]

    bronze_file.write_text("\n".join(json.dumps(r) for r in registros) + "\n", encoding="utf-8")
    silver_path = clean_endpoint_to_silver("intervals", 11291, bronze_root=tmp_path / "bronze", silver_root=tmp_path / "silver")

    assert silver_path.exists()
    assert silver_path.suffix == ".parquet"

    con = duckdb.connect()
    try:
        filas = con.execute(
            f"SELECT gap_to_leader, interval FROM '{silver_path}' ORDER BY interval").fetchall()
    finally:
        con.close()
    
    assert len(filas) == 2
    assert filas[0] == ('12', 'B5')
    assert filas[1] == ('13', 'C4')

def test_clean_drivers_deduplicated(tmp_path):
    bronze_dir = tmp_path / "bronze" / "endpoint=drivers" / "session_key=11291" / "ingest_date=2026-11-17"
    bronze_dir.mkdir(parents=True, exist_ok=True)
    bronze_file = bronze_dir / "fake.ndjson"

    def make_record(driver_number, ingested_at):
        return {
            "payload": {
                "meeting_key": 1,
                "session_key": 11291,
                "driver_number": driver_number,
                "broadcast_name": '12',
                "full_name": 'Somebody',
                "name_acronym": "SMB",
                "team_name": "SomeTeam",
                "team_colour": "SomeColor",
                "first_name": "Juan",
                "last_name": "Perez",
                "headshot_url": "ARC",
                "country_code": "ARG"
            }, 
            "meta": {
                "endpoint": "drivers",
                "session_key": 11291,
                "ingested_at": ingested_at,
            }
        }
    
    registros = [
        make_record(23, "2026-07-17T19:00:00.000Z"),
        make_record(23, "2026-07-17T19:00:00.000Z"),
        make_record(12, "2026-07-17T19:05:00.000Z")
    ]

    bronze_file.write_text("\n".join(json.dumps(r) for r in registros) + "\n", encoding="utf-8")
    silver_path = clean_endpoint_to_silver("drivers", 11291, bronze_root=tmp_path / "bronze", silver_root=tmp_path / "silver")

    assert silver_path.exists()
    assert silver_path.suffix == ".parquet"

    con = duckdb.connect()
    try:
        filas = con.execute(
            f"SELECT driver_number  FROM '{silver_path}' ORDER BY driver_number").fetchall()
    finally:
        con.close()
    
    assert len(filas) == 2
    assert filas[0] == (12,)
    assert filas[1] == (23,)

def test_clean_stints_deduplicated(tmp_path):
    bronze_dir = tmp_path / "bronze" / "endpoint=stints" / "session_key=11291" / "ingest_date=2026-11-17"
    bronze_dir.mkdir(parents=True, exist_ok=True)
    bronze_file = bronze_dir / "fake.ndjson"

    def make_record(stint_number, ingested_at):
        return {
            "payload": {
                "meeting_key": 1,
                "session_key": 11291,
                "driver_number": 43,
                "stint_number": stint_number,
                "lap_start": 1,
                "lap_end": 14,
                "compound": "ARC",
                "tyre_age_at_start": 140,
            }, 
            "meta": {
                "endpoint": "stints",
                "session_key": 11291,
                "ingested_at": ingested_at,
            }
        }
    
    registros = [
        make_record(23, "2026-07-17T19:00:00.000Z"),
        make_record(23, "2026-07-17T19:00:00.000Z"),
        make_record(12, "2026-07-17T19:05:00.000Z")
    ]

    bronze_file.write_text("\n".join(json.dumps(r) for r in registros) + "\n", encoding="utf-8")
    silver_path = clean_endpoint_to_silver("stints", 11291, bronze_root=tmp_path / "bronze", silver_root=tmp_path / "silver")

    assert silver_path.exists()
    assert silver_path.suffix == ".parquet"

    con = duckdb.connect()
    try:
        filas = con.execute(
            f"SELECT stint_number  FROM '{silver_path}' ORDER BY stint_number").fetchall()
    finally:
        con.close()
    
    assert len(filas) == 2
    assert filas[0] == (12,)
    assert filas[1] == (23,)


def test_clean_pit_deduplicated(tmp_path):
    bronze_dir = tmp_path / "bronze" / "endpoint=pit" / "session_key=11291" / "ingest_date=2026-11-17"
    bronze_dir.mkdir(parents=True, exist_ok=True)
    bronze_file = bronze_dir / "fake.ndjson"

    def make_record(lap_number, ingested_at):
        return {
            "payload": {
                "meeting_key": 1,
                "session_key": 11291,
                "driver_number": 43,
                "lap_number": lap_number,
                "date": "2026-07-16T19:00:00.000Z",
                "stop_duration": 3.1,
                "lane_duration": 17.1,
                "pit_duration": 14.2,
            }, 
            "meta": {
                "endpoint": "pit",
                "session_key": 11291,
                "ingested_at": ingested_at,
            }
        }
    
    registros = [
        make_record(23, "2026-07-17T19:00:00.000Z"),
        make_record(23, "2026-07-17T19:00:00.000Z"),
        make_record(24, "2026-07-17T19:05:00.000Z")
    ]

    bronze_file.write_text("\n".join(json.dumps(r) for r in registros) + "\n", encoding="utf-8")
    silver_path = clean_endpoint_to_silver("pit", 11291, bronze_root=tmp_path / "bronze", silver_root=tmp_path / "silver")

    assert silver_path.exists()
    assert silver_path.suffix == ".parquet"

    con = duckdb.connect()
    try:
        filas = con.execute(
            f"SELECT lap_number  FROM '{silver_path}' ORDER BY lap_number").fetchall()
    finally:
        con.close()
    
    assert len(filas) == 2
    assert filas[0] == (23,)
    assert filas[1] == (24,)

def test_clean_weather_deduplicated(tmp_path):
    bronze_dir = tmp_path / "bronze" / "endpoint=weather" / "session_key=11291" / "ingest_date=2026-11-17"
    bronze_dir.mkdir(parents=True, exist_ok=True)
    bronze_file = bronze_dir / "fake.ndjson"

    def make_record(date, ingested_at):
        return {
            "payload": {
                "meeting_key": 1,
                "session_key": 11291,
                "wind_direction": 1243,
                "rainfall": 1245,
                "date": date,
                "pressure": 3.1,
                "humidity": 17.1,
                "air_temperature": 14.2,
                "track_temperature": 43.2,
                "wind_speed": 14.2
            }, 
            "meta": {
                "endpoint": "weather",
                "session_key": 11291,
                "ingested_at": ingested_at,
            }
        }
    
    registros = [
        make_record("2026-07-16T19:00:00.000Z", "2026-07-17T19:00:00.000Z"),
        make_record("2026-07-16T19:00:00.000Z", "2026-07-17T19:00:00.000Z"),
        make_record("2026-07-16T19:05:00.000Z", "2026-07-17T19:05:00.000Z")
    ]

    bronze_file.write_text("\n".join(json.dumps(r) for r in registros) + "\n", encoding="utf-8")
    silver_path = clean_endpoint_to_silver("weather", 11291, bronze_root=tmp_path / "bronze", silver_root=tmp_path / "silver")

    assert silver_path.exists()
    assert silver_path.suffix == ".parquet"

    con = duckdb.connect()
    con.execute("SET Timezone='UTC'")
    try:
        filas = con.execute(
            f"SELECT date FROM '{silver_path}' ORDER BY date").fetchall()
    finally:
        con.close()
    
    assert len(filas) == 2
    assert filas[0] == (datetime.fromisoformat("2026-07-16T19:00:00.000Z"),)
    assert filas[1] == (datetime.fromisoformat("2026-07-16T19:05:00.000Z"),)

def test_clean_car_data_deduplicated(tmp_path):
    bronze_dir = tmp_path / "bronze" / "endpoint=car_data" / "session_key=11291" / "ingest_date=2026-11-17"
    bronze_dir.mkdir(parents=True, exist_ok=True)
    bronze_file = bronze_dir / "fake.ndjson"

    def make_record(driver_number, ingested_at):
        return {
            "payload": {
                "meeting_key": 1,
                "session_key": 11291,
                "driver_number": driver_number,
                "n_gear": 123,
                "speed": 1123,
                "brake": 11323,
                "throttle": 2324,
                "rpm": 233,
                "date": "2026-07-16T19:00:00.000Z",
                "drs": "Un DRS",
            }, 
            "meta": {
                "endpoint": "car_data",
                "session_key": 11291,
                "ingested_at": ingested_at,
            }
        }
    
    registros = [
        make_record(23, "2026-07-17T19:00:00.000Z"),
        make_record(23, "2026-07-17T19:00:00.000Z"),
        make_record(24, "2026-07-17T19:05:00.000Z")
    ]

    bronze_file.write_text("\n".join(json.dumps(r) for r in registros) + "\n", encoding="utf-8")
    silver_path = clean_endpoint_to_silver("car_data", 11291, bronze_root=tmp_path / "bronze", silver_root=tmp_path / "silver")

    assert silver_path.exists()
    assert silver_path.suffix == ".parquet"

    con = duckdb.connect()
    try:
        filas = con.execute(
            f"SELECT driver_number FROM '{silver_path}' ORDER BY driver_number").fetchall()
    finally:
        con.close()
    
    assert len(filas) == 2
    assert filas[0] == (23,)
    assert filas[1] == (24,)

def test_clean_session_happy_end(monkeypatch):
    llamadas = []

    def fake_clean(endpoint, session_key):
        llamadas.append((endpoint, session_key))
        return Path(f"/fake/{endpoint}.parquet")

    monkeypatch.setattr(clean, "clean_endpoint_to_silver", fake_clean)

    resultado = clean.clean_session_to_silver(11291, endpoints=["laps", "intervals"])

    assert llamadas == [("laps", 11291), ("intervals", 11291)]
    assert resultado == {
        "laps": Path("/fake/laps.parquet"),
        "intervals": Path("/fake/intervals.parquet")
    }

def test_clean_session_sad_end(monkeypatch):
    llamadas = []
    def fake_clean(endpoint, session_key):
        if endpoint == "weather":
            raise httpx.HTTPStatusError("boom", request=None, response=None)
        return Path(f"/fake/{endpoint}.parquet")

    monkeypatch.setattr(clean, "clean_endpoint_to_silver", fake_clean)

    resultado = clean.clean_session_to_silver(11291, endpoints=["laps", "weather", "intervals"])
    
    assert resultado["laps"] is not None
    assert resultado["weather"] is None
    assert resultado["intervals"] is not None