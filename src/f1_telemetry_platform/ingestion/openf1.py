import random
import time
from typing import Any
from f1_telemetry_platform.ingestion.rate_limit import RateLimiter

import httpx

RETRYABLE_STATUS = {429}
MAX_ATTEMPTS = 3
DEFAULT_RATE_LIMITER = RateLimiter(3, 30, clock=time.monotonic, sleep=time.sleep)

def is_retryable(status_code: int) -> bool:
    return status_code in RETRYABLE_STATUS or 500 <= status_code <= 599


def _backoff_delay(attempt: int) -> float:
    return 2**attempt + random.uniform(0, 0.25)


def fetch_session_endpoint(
    endpoint: str, session_key: int, rate_limiter:RateLimiter | None=None, **filters: Any
) -> list[dict]:
    limiter = rate_limiter if rate_limiter is not None else DEFAULT_RATE_LIMITER
    base_url = "https://api.openf1.org/v1/"
    url = f"{base_url}{endpoint.lstrip('/')}"
    params = {"session_key": session_key, **filters}
    for intento in range(MAX_ATTEMPTS):
        try:
            limiter.acquire()
            response = httpx.get(url, params=params, timeout=30.0)
        except httpx.TransportError:
            if intento == MAX_ATTEMPTS - 1:
                raise
            time.sleep(_backoff_delay(intento))
            continue

        if is_retryable(response.status_code) and intento < MAX_ATTEMPTS - 1:
            time.sleep(_backoff_delay(intento))
            continue

        response.raise_for_status()
        return response.json()
    raise RuntimeError("unreachable")
