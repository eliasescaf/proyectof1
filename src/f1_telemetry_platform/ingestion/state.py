import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _filters_key(filters: dict[str, Any]) -> str:
    return json.dumps(filters, sort_keys=True, separators=(",", ":"))


def _connect(state_path: Path) -> sqlite3.Connection:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(state_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ingestions (
            endpoint TEXT NOT NULL,
            session_key INTEGER NOT NULL,
            filters_key TEXT NOT NULL,
            output_path TEXT NOT NULL,
            completed_at TEXT NOT NULL,
            PRIMARY KEY (endpoint, session_key, filters_key)
        )
        """
    )
    return conn


def get_completed_path(
    endpoint: str, session_key: int, filters: dict[str, Any], state_path: Path
) -> Path | None:
    conn = _connect(state_path)
    try:
        row = conn.execute(
            """
            SELECT output_path from ingestions
            WHERE endpoint = ? AND session_key = ? AND filters_key = ?
            """,
            (endpoint, session_key, _filters_key(filters)),
        ).fetchone()
    finally:
        conn.close()

    return Path(row[0]) if row else None


def mark_completed(
    endpoint: str,
    session_key: int,
    filters: dict[str, Any],
    output_path: Path,
    state_path: Path,
) -> None:
    conn = _connect(state_path)
    try:
        conn.execute(
            """
            INSERT INTO ingestions (endpoint, session_key, filters_key, output_path, completed_at)
            VALUES(?, ?, ?, ?, ?)
            ON CONFLICT (endpoint, session_key, filters_key)
            DO UPDATE SET output_path = EXCLUDED.output_path,
                          completed_at = EXCLUDED.completed_at
            """,
            (
                endpoint,
                session_key,
                _filters_key(filters),
                str(output_path),
                datetime.now(UTC).isoformat(),
            ),
        )
        conn.commit()
    finally:
        conn.close()
