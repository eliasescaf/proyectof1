import httpx
import pytest

from f1_telemetry_platform.ingestion import openf1


def make_response(status_code: int, json_data=None) -> httpx.Response:
    request = httpx.Request("GET", "https://api.openf1.org/v1/laps")
    return httpx.Response(status_code, json=json_data, request=request)


def test_get_reintentos(monkeypatch):
    respuestas = iter(
        [
            make_response(429),
            make_response(200, [{"driver_number": 41}, {"lap_number": 1}]),
        ]
    )
    llamadas = []

    def fake_get(url, params=None, timeout=None):
        llamadas.append((url, params, timeout))
        return next(respuestas)

    monkeypatch.setattr(openf1.httpx, "get", fake_get)
    monkeypatch.setattr(openf1.time, "sleep", lambda _: None)

    resultado = openf1.fetch_session_endpoint("laps", 11291)

    assert resultado == [{"driver_number": 41}, {"lap_number": 1}]
    assert len(llamadas) == 2


def test_404(monkeypatch):
    respuestas = iter([make_response(404)])
    llamadas = []

    def fake_get(url, params=None, timeout=None):
        llamadas.append((url, params, timeout))
        return next(respuestas)

    monkeypatch.setattr(openf1.httpx, "get", fake_get)
    monkeypatch.setattr(openf1.time, "sleep", lambda _: None)

    with pytest.raises(httpx.HTTPStatusError):
        openf1.fetch_session_endpoint("laps", 11291)

    assert len(llamadas) == 1


def test_retries_server_error(monkeypatch):
    respuestas = iter(
        [make_response(500), make_response(200, [{"driver_number": 41}, {"laps": 1}])]
    )
    llamadas = []

    def fake_get(url, params=None, timeout=None):
        llamadas.append((url, params, timeout))
        return next(respuestas)

    monkeypatch.setattr(openf1.httpx, "get", fake_get)
    monkeypatch.setattr(openf1.time, "sleep", lambda _: None)

    resultado = openf1.fetch_session_endpoint("laps", 11291)

    assert resultado == [{"driver_number": 41}, {"laps": 1}]
    assert len(llamadas) == 2

def test_connect_timeout(monkeypatch):
    respuestas = iter(["timeout", make_response(200, [{"driver_number": 41}, {"laps": 1}])])
    llamadas = []

    def fake_get(url, params=None, timeout=None):
        llamadas.append((url, params, timeout))
        respuesta = next(respuestas)
        if respuesta == "timeout":
            raise httpx.ConnectTimeout("timeout esperado")
        return respuesta

    monkeypatch.setattr(openf1.httpx, "get", fake_get)
    monkeypatch.setattr(openf1.time, "sleep", lambda _:None)

    resultado = openf1.fetch_session_endpoint("laps", 11291)

    assert resultado == [{"driver_number": 41}, {"laps": 1}]
    assert len(llamadas) == 2
