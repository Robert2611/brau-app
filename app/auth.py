"""HTTP Basic Auth for everything but the health check, and the check of the
Origin header: the browser sends the credentials along by itself, so another
web page must not be able to change anything with them."""

import base64
import binascii
import secrets

from fastapi import Request
from fastapi.responses import JSONResponse, Response
from starlette.datastructures import Headers

OPEN_PATH = "/healthz"
CHANGING_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def credentials_valid(header: str | None, user: str, password: str) -> bool:
    scheme, _, encoded = (header or "").partition(" ")
    if scheme.lower() != "basic":
        return False
    try:
        given_user, _, given_password = base64.b64decode(encoded, validate=True).decode("utf-8").partition(":")
    except (binascii.Error, UnicodeDecodeError):
        return False
    # compare both, so the time taken doesn't tell which one is wrong
    user_ok = secrets.compare_digest(given_user.encode(), user.encode())
    password_ok = secrets.compare_digest(given_password.encode(), password.encode())
    return user_ok and password_ok


def origin_allowed(method: str, headers: Headers) -> bool:
    """A changing request must come from a page of this app. Browsers always
    send Origin with such requests; without it, the request is refused."""
    if method.upper() not in CHANGING_METHODS:
        return True
    origin, host = headers.get("origin"), headers.get("host")
    return bool(origin and host) and origin.partition("://")[2] == host


async def protect(request: Request, call_next) -> Response:
    settings = request.app.state.settings
    if settings.auth_password and request.url.path != OPEN_PATH:
        if not credentials_valid(request.headers.get("authorization"), settings.auth_user, settings.auth_password):
            return JSONResponse(
                {"code": "unauthorized", "params": {}},
                status_code=401,
                headers={"WWW-Authenticate": 'Basic realm="Brau-App", charset="UTF-8"'},
            )
    if not origin_allowed(request.method, request.headers):
        return JSONResponse({"code": "origin_not_allowed", "params": {}}, status_code=403)
    return await call_next(request)
