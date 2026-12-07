"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from .config import get_settings
from .database import check_database_connection
from .database import engine
from .routes.startups import router as startups_router
from .routes.founders import router as founders_router
from .routes.contacts import router as contacts_router
from .routes.sources import router as sources_router
from .routes.profiles import router as profiles_router
from .routes.outreach import router as outreach_router
from .routes.matching import router as matching_router

settings = get_settings()

app = FastAPI(
    title="FounderConnect API",
    description="Backend foundation for startup founder discovery and personalized outreach.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(startups_router)
app.include_router(founders_router)
app.include_router(contacts_router)
app.include_router(sources_router)
app.include_router(profiles_router)
app.include_router(outreach_router)
app.include_router(matching_router)


@app.exception_handler(IntegrityError)
async def integrity_handler(request, exc: IntegrityError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "The operation conflicts with existing data"})


@app.exception_handler(SQLAlchemyError)
async def database_handler(request, exc: SQLAlchemyError) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": "Database operation unavailable"})


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Return basic application availability."""
    return {"status": "ok"}


@app.get("/health/db", tags=["health"], response_model=None)
def database_health() -> dict[str, str] | JSONResponse:
    """Return whether the configured database accepts a simple query."""
    if not check_database_connection():
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return {"status": "ok", "dialect": engine.dialect.name}
