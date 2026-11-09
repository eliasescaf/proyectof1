import time
from typing import Any

import httpx

RETRYABLE_STATUS = {429}
MAX_ATTEMPTS = 3


def is_retryable(status_code: int) -> bool:
    return status_code in RETRYABLE_STATUS or 500 <= status_code <= 599


def fetch_session_endpoint(
    endpoint: str, session_key: int, **filters: Any
) -> list[dict]:
    base_url = "https://api.openf1.org/v1/"
    url = f"{base_url}{endpoint.lstrip('/')}"
    params = {"session_key": session_key, **filters}
    for intento in range(MAX_ATTEMPTS):
        try:
            response = httpx.get(url, params=params, timeout=30.0)
        except httpx.TransportError:
            if intento == MAX_ATTEMPTS - 1:
                raise
            time.sleep(2**intento)
            continue

        if is_retryable(response.status_code) and intento < MAX_ATTEMPTS - 1:
            time.sleep(2**intento)
            continue

        response.raise_for_status()
        return response.json()
    raise RuntimeError("unreachable")
