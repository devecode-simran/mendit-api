import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from errors import AppError
from middleware import RequestLogMiddleware
from routers import register_routers
from store import store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("medidash")


@asynccontextmanager
async def lifespan(_: FastAPI):
    store.init()
    logger.info("MediDash API ready · database · demo catalogue (not a licensed pharmacy)")
    yield
    logger.info("MediDash API shutdown")


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Demo quick-commerce pharmacy API. Orders and stock persist in SQLite/Postgres. "
            "Not a licensed pharmacy — no real dispensing, payments, or Rx verification."
        ),
        lifespan=lifespan,
    )
    application.add_middleware(RequestLogMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origin_regex=settings.cors_origin_regex,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse({"detail": exc.message}, status_code=exc.status_code)

    register_routers(application)

    @application.get("/")
    def root() -> dict:
        return {"app": "MediDash API", "health": "/api/health", "docs": "/docs"}

    return application


app = create_app()
