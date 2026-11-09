import os
from pathlib import Path
from typing import Any

from f1_telemetry_platform.ingestion.bronze import write_bronze
from f1_telemetry_platform.ingestion.openf1 import fetch_session_endpoint
from f1_telemetry_platform.ingestion.state import get_completed_path, mark_completed

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_ROOT = PROJECT_ROOT / "data"
STATE_PATH = DATA_ROOT / Path(os.environ.get("F1_STATE_PATH", DATA_ROOT / "state.db"))


def ingest_endpoint(endpoint: str, session_key: int, **filters: Any) -> Path:
    existente = get_completed_path(endpoint, session_key, filters, STATE_PATH)
    if existente is not None:
        return existente

    records = fetch_session_endpoint(endpoint, session_key, **filters)
    ruta = write_bronze(records, endpoint, session_key, **filters)
    mark_completed(endpoint, session_key, filters, ruta, STATE_PATH)
    return ruta
