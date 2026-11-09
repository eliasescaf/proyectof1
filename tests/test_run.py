from pathlib import Path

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
