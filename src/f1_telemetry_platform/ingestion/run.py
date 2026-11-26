import os
from pathlib import Path
from typing import Any

from f1_telemetry_platform.ingestion.bronze import write_bronze
from f1_telemetry_platform.ingestion.openf1 import fetch_session_endpoint
from f1_telemetry_platform.ingestion.state import get_completed_path, mark_completed

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_ROOT = PROJECT_ROOT / "data"
STATE_PATH = DATA_ROOT / Path(os.environ.get("F1_STATE_PATH", DATA_ROOT / "state.db"))
DEFAULT_SESSION_ENDPOINTS = ["drivers", "laps", "intervals", "weather", "pit", "stints", "car_data"]
DEFAULT_CAR_DRIVERS = [41]


def ingest_endpoint(endpoint: str, session_key: int, **filters: Any) -> Path:
    existente = get_completed_path(endpoint, session_key, filters, STATE_PATH)
    if existente is not None:
        return existente

    records = fetch_session_endpoint(endpoint, session_key, **filters)
    ruta = write_bronze(records, endpoint, session_key, **filters)
    mark_completed(endpoint, session_key, filters, ruta, STATE_PATH)
    return ruta

def ingest_session(session_key: int, endpoints: list[str] | None = None) -> dict[str, Path | None]:
    if endpoints is None:
        endpoints = DEFAULT_SESSION_ENDPOINTS
    
    resultados: dict[str, Path|None] = {}
    errores: dict[str, str] = {}

    for endpoint in endpoints:
        if endpoint == "car_data":
            for driver in DEFAULT_CAR_DRIVERS:
                key = f"car_data/{driver}"
                try:
                    resultados[key] = ingest_endpoint("car_data", session_key, driver_number=driver)
                except Exception as e:
                    resultados[key] = None
                    errores[key] = str(e)
                    print(f"[ingest_session] {key} falló: {e}")
            continue
        try:
            resultados[endpoint] = ingest_endpoint(endpoint, session_key)
        except Exception as e:
            resultados[endpoint] = None
            errores[endpoint] = str(e)
            print(f"[ingest_session] {endpoint} fallo: {e}")

    if errores:
        print(f"[ingest_session] {len(errores)} endpoint(s) fallaron: {list(errores)}")

    return resultados
