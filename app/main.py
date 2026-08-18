"""FastAPI application entry point."""

from fastapi import FastAPI

from app.config import settings
from app.routers import links, tags, users

app = FastAPI(
    title="linkstash",
    description="A personal link vault — save, tag, and search URLs via REST.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(users.router)
app.include_router(links.router)
app.include_router(tags.router)


@app.get("/health", tags=["meta"])
def health() -> dict:
    """Return service status and current environment.

    Used by the load balancer and CI smoke tests.
    """
    return {"status": "ok", "env": settings.app_env}
