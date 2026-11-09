import json

from f1_telemetry_platform.ingestion.bronze import write_bronze


def test_write_bronze_creates_ndjson(tmp_path):
    records_test = [
        {"driver_number": 1, "lap_duration": 90.5},
        {"driver_number": 2, "lap_duration": 95.3},
    ]
    ruta = write_bronze(
        records_test, "laps", 11291, data_root=tmp_path, driver_number=41
    )

    assert ruta.exists()
    assert ruta.suffix == ".ndjson"

    lineas = ruta.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 2

    primera = json.loads(lineas[0])
    assert primera["payload"] == records_test[0]
    assert primera["meta"]["endpoint"] == "laps"
    assert primera["meta"]["session_key"] == 11291
    assert primera["meta"]["source"] == "openf1_rest"
    assert primera["meta"]["filters"] == {"driver_number": 41}

    assert list(tmp_path.rglob("*.tmp")) == []
