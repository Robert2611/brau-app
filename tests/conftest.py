import base64
import json
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.settings import Settings

USER, PASSWORD = "brauer", "Hopfen & Mälz: 1516"


def utc_now() -> str:
    """Now, in the format of app-host's status file."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def basic(user: str, password: str) -> dict:
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()}


@pytest.fixture
def settings(tmp_path) -> Settings:
    status_dir = tmp_path / "status"
    status_dir.mkdir()
    return Settings(
        db_path=tmp_path / "data" / "brau.sqlite3",
        auth_user=USER,
        auth_password=PASSWORD,
        status_dir=status_dir,
    )


@pytest.fixture
def anonymous(settings):
    """A client without login."""
    with TestClient(create_app(settings)) as client:
        yield client


@pytest.fixture
def client(anonymous):
    """A client with login that sends Origin like a browser."""
    anonymous.headers.update(basic(USER, PASSWORD) | {"Origin": "http://testserver"})
    return anonymous


@pytest.fixture
def write_status(settings):
    """Writes the status file the way app-host does."""

    def write(**changes) -> None:
        status = {
            "format_version": 1,
            "written_at": utc_now(),
            "app_host_url": "http://192.168.1.20:8090/apps/brau-app",
            "backup": {"last_success_at": "2026-12-20T12:41:10Z", "error": None, "nas_mounted": True},
            "update": {"installed_version": "v0.1.0", "latest_version": "v0.1.0"},
        }
        (settings.status_dir / "status.json").write_text(json.dumps(status | changes), "utf-8")

    return write
