
from fastapi import FastAPI

from app.api.router import api_router
from app.api.routes import health
from app.core.config import get_settings


settings = get_settings()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    description=(
        "An AI-powered enterprise document "
        "intelligence platform"
    )
)


# Register health router
app.include_router(health.router)


# Register versioned API routes
app.include_router(api_router)


@app.get("/")
def home():
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health"
    }
