"""Errors of the API as {code, params}. The backend holds no German text; the
frontend translates the codes."""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


class ApiError(Exception):
    """An error a route reports on purpose."""

    def __init__(self, status: int, code: str, **params) -> None:
        super().__init__(code)
        self.status, self.code, self.params = status, code, params


HTTP_CODES = {404: "not_found", 405: "method_not_allowed"}


def register(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def api_error(_, error: ApiError) -> JSONResponse:
        return JSONResponse({"code": error.code, "params": error.params}, status_code=error.status)

    @app.exception_handler(HTTPException)
    async def http_error(_, error: HTTPException) -> JSONResponse:
        code = HTTP_CODES.get(error.status_code, "http_error")
        return JSONResponse({"code": code, "params": {}}, status_code=error.status_code, headers=error.headers)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_, error: RequestValidationError) -> JSONResponse:
        # the input itself isn't sent back
        errors = [{"field": ".".join(str(part) for part in e["loc"][1:]), "code": e["type"]} for e in error.errors()]
        return JSONResponse({"code": "validation_error", "params": {"errors": errors}}, status_code=422)
