"""Runtime configuration, held per app instance.

`Settings.from_env()` is what production uses; nothing else reads the environment.
Tests build a `Settings` themselves and pass it to `main.create_app()`.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from fastapi import Request


@dataclass(frozen=True)
class Settings:
    db_path: Path = Path("/data/brau.sqlite3")
    auth_user: str = "admin"
    auth_password: str = ""  # empty disables the login, for local development only
    app_version: str = "dev"  # release tag, set in the image
    status_dir: Path = Path("/app-host-status")  # app-host's status file, mounted read-only

    @classmethod
    def from_env(cls, env: Mapping[str, str] = os.environ) -> "Settings":
        default = cls()
        return cls(
            db_path=Path(env.get("DB_PATH", default.db_path)),
            auth_user=env.get("BASIC_AUTH_USER", default.auth_user),
            auth_password=env.get("BASIC_AUTH_PASSWORD", default.auth_password),
            app_version=env.get("APP_VERSION", default.app_version),
            status_dir=Path(env.get("APP_HOST_STATUS_DIR", default.status_dir)),
        )


def get_settings(request: Request) -> Settings:
    """FastAPI dependency: the settings of the app serving this request."""
    return request.app.state.settings
