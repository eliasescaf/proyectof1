from pathlib import Path

from f1_telemetry_platform.ingestion.state import get_completed_path, mark_completed


def test_get_and_mark(tmp_path):
    state_path = tmp_path / "state.db"
    ruta = Path("/data/bronze/endpoint=laps/session_key=11291/ingest_143022.ndjson")

    assert get_completed_path("laps", 11291, {}, state_path) is None
    mark_completed("laps", 11291, {}, ruta, state_path)
    assert get_completed_path("laps", 11291, {}, state_path) == ruta


def test_get_no_registered(tmp_path):
    state_path = tmp_path / "state.db"
    assert get_completed_path("laps", 11291, {}, state_path) is None


def test_filtros_en_la_identidad(tmp_path):
    state_path = tmp_path / "state_db"
    ruta_colapinto = Path("/data/bronze/.../car_data_41.ndjson")

    mark_completed("car_data", 11291, {"driver_number": 41}, ruta_colapinto, state_path)

    assert (
        get_completed_path("car_data", 11291, {"driver_number": 41}, state_path)
        == ruta_colapinto
    )
    assert (
        get_completed_path("car_data", 11291, {"driver_number": 43}, state_path) is None
    )


def test_order_filters(tmp_path):
    state_path = tmp_path / "state.db"
    ruta = Path("/data/bronze/.../x.ndjson")

    mark_completed("car_data", 11291, {"a": 1, "b": 2}, ruta, state_path)

    assert get_completed_path("car_data", 11291, {"b": 2, "a": 1}, state_path) == ruta
