import json
from datetime import UTC, datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def write_bronze(
    records,
    endpoint: str,
    session_key: int,
    data_root: Path = PROJECT_ROOT / "data",
    **filters,
) -> Path:
    now = datetime.now(UTC)
    ingested_at = now.isoformat()
    ingest_date = now.strftime("%Y-%m-%d")
    base_dir = (
        data_root
        / "bronze"
        / f"endpoint={endpoint}"
        / f"session_key={session_key}"
        / f"ingest_date={ingest_date}"
    )
    base_dir.mkdir(parents=True, exist_ok=True)

    run_ts = now.strftime("%H%M%S_%f")
    file_path = base_dir / f"ingest_{run_ts}.ndjson"
    temp_path = base_dir / f"ingest_{run_ts}.tmp"

    with temp_path.open("w", encoding="utf-8") as f:
        for record in records:
            line = {
                "payload": record,
                "meta": {
                    "endpoint": endpoint,
                    "session_key": session_key,
                    "source": "openf1_rest",
                    "ingested_at": ingested_at,
                    "schema_version": 1,
                    "filters": filters,
                },
            }
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
    temp_path.replace(file_path)

    return file_path
