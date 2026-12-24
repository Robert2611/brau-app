"""App factory and the instance uvicorn serves (`uvicorn app.main:app`)."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.staticfiles import StaticFiles

from . import app_host_routes, auth, db, errors
from .brews import routes as brew_routes
from .master_data import routes as master_data_routes
from .recipes import routes as recipe_routes
from .settings import Settings, get_settings

STATIC_DIR = Path(__file__).parent / "static"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings: Settings = app.state.settings
    if not settings.auth_password:
        log.warning("BASIC_AUTH_PASSWORD is empty: the app is open to everyone who can reach it")
    db.init(settings.db_path)
    yield


async def revalidate(request: Request, call_next):
    """The browser asks for every file again (cheap with ETag), so it never
    mixes the pages of two versions after an update."""
    response = await call_next(request)
    response.headers.setdefault("Cache-Control", "no-cache")
    return response


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    app = FastAPI(
        title="Brau-App",
        version=settings.app_version,
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.middleware("http")(revalidate)
    app.middleware("http")(auth.protect)
    errors.register(app)

    @app.get("/healthz", include_in_schema=False)
    def healthz(settings: Settings = Depends(get_settings)) -> dict:
        """Open without login. Fails when the database can't be read."""
        with db.read(settings.db_path) as conn:
            db.schema_version(conn)
        return {"status": "ok"}

    app.include_router(app_host_routes.router)
    app.include_router(master_data_routes.router)
    app.include_router(brew_routes.router)
    app.include_router(recipe_routes.router)
    # last: it answers every path the routes above don't
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
    return app


app = create_app()
