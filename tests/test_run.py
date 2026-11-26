from pathlib import Path
import httpx

from f1_telemetry_platform.ingestion import run


def test_ingest_endpoint(monkeypatch, tmp_path):
    llamadas = {"fetch": [], "write": []}
    records_falsos = [{"driver_number": 1}, {"lap_number": 1}]
    ruta_falsa = Path("/tmp/falsa/laps.ndjson")

    def fake_fetch(endpoint, session_key, **filters):
        llamadas["fetch"].append((endpoint, session_key, filters))
        return records_falsos

    def fake_write(records, endpoint, session_key, **filters):
        llamadas["write"].append((records, endpoint, session_key, filters))
        return ruta_falsa

    monkeypatch.setattr(run, "fetch_session_endpoint", fake_fetch)
    monkeypatch.setattr(run, "write_bronze", fake_write)
    monkeypatch.setattr(run, "STATE_PATH", tmp_path / "state.db")

    resultado = run.ingest_endpoint("laps", 11291)

    assert llamadas["fetch"] == [("laps", 11291, {})]
    assert llamadas["write"] == [(records_falsos, "laps", 11291, {})]
    assert resultado == ruta_falsa


def test_idempotency(monkeypatch, tmp_path):
    llamadas = {"fetch": [], "write": []}
    records_falsos = [{"driver_number": 1}, {"lap_number": 1}]
    ruta_falsa = Path("/tmp/falsa/laps.ndjson")

    def fake_fetch(endpoint, session_key, **filters):
        llamadas["fetch"].append((endpoint, session_key, filters))
        return records_falsos

    def fake_write(records, endpoint, session_key, **filters):
        llamadas["write"].append((records, endpoint, session_key, filters))
        return ruta_falsa

    monkeypatch.setattr(run, "fetch_session_endpoint", fake_fetch)
    monkeypatch.setattr(run, "write_bronze", fake_write)
    monkeypatch.setattr(run, "STATE_PATH", tmp_path / "state.db")

    resultado1 = run.ingest_endpoint("laps", 11291)
    resultado2 = run.ingest_endpoint("laps", 11291)

    assert len(llamadas["fetch"]) == 1
    assert len(llamadas["write"]) == 1
    assert resultado1 == resultado2

def test_ingest_session_happy_end(monkeypatch):
    llamadas = []

    def fake_ingest(endpoint, session_key):
        llamadas.append((endpoint, session_key))
        return Path(f"/fake/{endpoint}.ndjson")

    monkeypatch.setattr(run, "ingest_endpoint", fake_ingest)

    resultado = run.ingest_session(11291, endpoints=["laps", "intervals"])

    assert llamadas == [("laps", 11291), ("intervals", 11291)]
    assert resultado == {
        "laps": Path("/fake/laps.ndjson"),
        "intervals": Path("/fake/intervals.ndjson")
    }

def test_ingest_session_sad_end(monkeypatch):
    llamadas = []

    def fake_ingest(endpoint, session_key):
        if endpoint == "weather":
            raise httpx.HTTPStatusError("boom", request=None, response=None)
        return Path(f"/fake/{endpoint}.ndjson")
    
    monkeypatch.setattr(run, "ingest_endpoint", fake_ingest)

    resultado = run.ingest_session(11291, endpoints=["laps", "weather", "intervals"])
    
    assert resultado["laps"] is not None
    assert resultado["weather"] is None
    assert resultado["intervals"] is not None

def test_ingest_session_car_data_and_driver(monkeypatch):
    llamadas = []

    def fake_ingest(endpoint, session_key, **filters):
        llamadas.append((endpoint, session_key, filters))
        return Path(f"/fake/{endpoint}_{filters}.ndjson")
    
    monkeypatch.setattr(run, "ingest_endpoint", fake_ingest)

    resultado = run.ingest_session(11291, endpoints=["car_data"])

    assert llamadas == [("car_data", 11291, {"driver_number": 41})]
    assert "car_data/41" in resultado
