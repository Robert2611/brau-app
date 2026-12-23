"""Login, Origin check, errors, health check and app-host's status over HTTP."""

import logging

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.settings import Settings

from .conftest import PASSWORD, USER, basic


@pytest.mark.parametrize("path", ["/", "/app.js", "/api/app-host/status", "/app-host-warning.js", "/api/openapi.json", "/nothing"])
def test_login_is_required(anonymous, path):
    response = anonymous.get(path)
    assert response.status_code == 401
    assert response.headers["www-authenticate"].startswith("Basic ")
    assert response.json() == {"code": "unauthorized", "params": {}}


@pytest.mark.parametrize("headers", [
    basic(USER, "wrong"),
    basic("wrong", PASSWORD),
    basic(USER, ""),
    {"Authorization": "Basic not-base64!"},
    {"Authorization": "Basic /w=="},
    {"Authorization": "Bearer abc"},
])
def test_wrong_login(anonymous, headers):
    assert anonymous.get("/", headers=headers).status_code == 401


def test_right_login(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Brau-App" in response.text
    assert response.headers["cache-control"] == "no-cache"


def test_empty_password_disables_login_with_a_warning(tmp_path, caplog):
    app = create_app(Settings(db_path=tmp_path / "brau.sqlite3", status_dir=tmp_path))
    with caplog.at_level(logging.WARNING), TestClient(app) as client:
        assert client.get("/").status_code == 200
    assert "BASIC_AUTH_PASSWORD is empty" in caplog.text


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH", "DELETE"])
@pytest.mark.parametrize("origin", ["http://evil.example", "http://testserver.evil.example", "null", None])
def test_changes_from_other_pages_are_refused(client, method, origin):
    del client.headers["Origin"]
    response = client.request(method, "/api/nothing", headers={"Origin": origin} if origin else {})
    assert response.status_code == 403
    assert response.json()["code"] == "origin_not_allowed"


def test_changes_from_the_own_page_pass_the_check(client):
    assert client.post("/api/nothing").status_code != 403


def test_unknown_path_is_an_error_code(client):
    response = client.get("/api/nothing")
    assert response.status_code == 404
    assert response.json() == {"code": "not_found", "params": {}}


def test_health_check_is_open(anonymous):
    response = anonymous.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_check_fails_with_a_broken_database(settings):
    with TestClient(create_app(settings), raise_server_exceptions=False) as client:
        for file in settings.db_path.parent.iterdir():
            file.unlink()
        settings.db_path.write_bytes(b"not a database" * 1000)
        assert client.get("/healthz").status_code == 500


def test_status_without_file_is_unreachable(client):
    assert client.get("/api/app-host/status").json()["problems"] == ["app_host_unreachable"]


def test_status_from_app_host(client, write_status):
    write_status()
    status = client.get("/api/app-host/status").json()
    assert status["ok"] is True
    assert status["last_backup_at"] == "2026-12-20T12:41:10Z"


def test_warning_component_is_served(client):
    response = client.get("/app-host-warning.js")
    assert response.headers["content-type"].startswith("text/javascript")
    assert "app-host-warning" in response.text


def test_settings_from_env(tmp_path):
    settings = Settings.from_env({
        "DB_PATH": str(tmp_path / "x.sqlite3"),
        "BASIC_AUTH_USER": "u",
        "BASIC_AUTH_PASSWORD": "p",
        "APP_VERSION": "v1.2.3",
        "APP_HOST_STATUS_DIR": str(tmp_path),
    })
    assert settings == Settings(tmp_path / "x.sqlite3", "u", "p", "v1.2.3", tmp_path)
    assert Settings.from_env({}) == Settings()
