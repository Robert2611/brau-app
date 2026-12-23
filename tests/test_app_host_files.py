"""The contract with app-host: app-host/app.yaml and app-host/compose.yml."""

from pathlib import Path

import yaml
from app_host_client import load_description

FILES = Path(__file__).parent.parent / "app-host"


def test_description():
    description = load_description(FILES / "app.yaml")
    assert description.name == "brau-app"
    assert description.image == "ghcr.io/robert2611/brau-app"
    assert description.default_port == 8081
    assert description.health_check_path == "/healthz"
    assert description.export_command == ("python", "-m", "app.export")
    assert description.backup.schedule == "on_change"
    assert [(s.name, s.secret) for s in description.settings] == [("BASIC_AUTH_USER", False), ("BASIC_AUTH_PASSWORD", True)]


def test_compose_matches_the_description():
    description = load_description(FILES / "app.yaml")
    services = yaml.safe_load((FILES / "compose.yml").read_text("utf-8"))["services"]
    assert list(services) == ["app"]
    app = services["app"]
    assert (app["image"], app["user"], app["ports"]) == ("${APP_IMAGE}", "${APP_USER}", ["${APP_PORT}:8000"])
    assert app["volumes"] == ["${APP_DATA_DIR}:/data", "${APP_STATUS_DIR}:/app-host-status:ro"]
    assert app["environment"]["DB_PATH"] == f"/data/{description.database}"
    assert app["environment"]["APP_HOST_STATUS_DIR"] == "/app-host-status"
    for setting in description.settings:
        assert app["environment"][setting.name] == f"${{{setting.name}}}"
