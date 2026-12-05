"""T0.3: /health, request ID, JSON access log, unhandled-error shape."""

import json
import re

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app


def _client() -> tuple[FastAPI, TestClient]:
    # Build the app inside the test so logging binds to pytest's captured stdout.
    app = create_app()
    return app, TestClient(app)


def _log_lines(out: str) -> list[dict[str, object]]:
    return [json.loads(line) for line in out.splitlines() if line.startswith("{")]


def test_health_returns_200_with_version() -> None:
    _, client = _client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {
        "status": "ok",
        "version": get_settings().app_version,
        "env": get_settings().app_env,
    }


def test_request_id_is_minted_and_echoed() -> None:
    _, client = _client()
    resp = client.get("/health")
    assert re.fullmatch(r"[0-9a-f]{32}", resp.headers["x-request-id"])


def test_safe_incoming_request_id_is_kept() -> None:
    _, client = _client()
    resp = client.get("/health", headers={"X-Request-ID": "lb-abc.123_x"})
    assert resp.headers["x-request-id"] == "lb-abc.123_x"


@pytest.mark.parametrize("bad", ["has space", "a" * 65, "x\ny", "<script>"])
def test_unsafe_incoming_request_id_is_replaced(bad: str) -> None:
    _, client = _client()
    resp = client.get("/health", headers={"X-Request-ID": bad})
    assert resp.headers["x-request-id"] != bad
    assert re.fullmatch(r"[0-9a-f]{32}", resp.headers["x-request-id"])


def test_access_log_is_one_json_line_with_request_id(capsys: pytest.CaptureFixture[str]) -> None:
    _, client = _client()
    rid = client.get("/health").headers["x-request-id"]
    access = [r for r in _log_lines(capsys.readouterr().out) if r["logger"] == "ruveqalabs.access"]
    assert len(access) == 1
    line = access[0]
    assert line["request_id"] == rid
    assert (line["method"], line["path"], line["status"]) == ("GET", "/health", 200)
    assert isinstance(line["duration_ms"], float)


def test_unhandled_error_returns_json_500_with_request_id(
    capsys: pytest.CaptureFixture[str],
) -> None:
    app, client = _client()

    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError("secret internal detail")

    resp = client.get("/boom")
    rid = resp.headers["x-request-id"]
    assert resp.status_code == 500
    body = resp.json()
    assert body["error"]["code"] == "internal_error"
    assert body["error"]["request_id"] == rid
    assert "secret internal detail" not in resp.text  # detail stays in logs only

    lines = _log_lines(capsys.readouterr().out)
    err = next(r for r in lines if r["logger"] == "ruveqalabs.errors")
    assert err["request_id"] == rid and "secret internal detail" in str(err["exc"])
    access = next(r for r in lines if r["logger"] == "ruveqalabs.access")
    assert access["status"] == 500 and access["request_id"] == rid
