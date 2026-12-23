"""What the app shows about app-host: its status file, which app-host writes
every minute, and the warning component from the same package."""

from app_host_client import read_status, warning_js
from fastapi import APIRouter, Depends
from fastapi.responses import Response

from .settings import Settings, get_settings

router = APIRouter()


@router.get("/api/app-host/status")
def app_host_status(settings: Settings = Depends(get_settings)) -> dict:
    """Never fails: a missing or invalid file reads as "app-host not reachable"."""
    return read_status(settings.status_dir).to_dict()


@router.get("/app-host-warning.js", include_in_schema=False)
def app_host_warning_js() -> Response:
    return Response(warning_js(), media_type="text/javascript; charset=utf-8")
