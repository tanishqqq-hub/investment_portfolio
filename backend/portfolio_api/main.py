import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from portfolio_api.database import DatabaseUnavailable
from portfolio_api.routers import auth, health, portfolios
from portfolio_api.settings import get_settings


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_settings().validate()
    yield


settings = get_settings()
is_production = settings.app_env == "production"
app = FastAPI(
    title="Investment Portfolio API",
    version="1.0.0",
    docs_url=None if is_production else "/docs",
    redoc_url=None if is_production else "/redoc",
    openapi_url=None if is_production else "/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=list(settings.allowed_hosts),
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST","options"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(DatabaseUnavailable)
async def database_unavailable_handler(
    _: Request, error: DatabaseUnavailable
) -> JSONResponse:
    logger.error("Database is unavailable: %s", error.__class__.__name__)
    return JSONResponse(
        status_code=503,
        content={"detail": "Database is unavailable"},
    )


@app.exception_handler(RequestValidationError)
async def request_validation_handler(
    _: Request, error: RequestValidationError
) -> JSONResponse:
    errors = [
        {
            "loc": item["loc"],
            "msg": item["msg"],
            "type": item["type"],
        }
        for item in error.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})


@app.exception_handler(Exception)
async def internal_error_handler(_: Request, error: Exception) -> JSONResponse:
    logger.error("Unhandled API error: %s", error.__class__.__name__, exc_info=error)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Cache-Control"] = "no-store"
    return response


app.include_router(health.router)
app.include_router(auth.router, prefix="/api")
app.include_router(portfolios.router, prefix="/api")
