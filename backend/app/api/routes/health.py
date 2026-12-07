
from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_app_settings
from app.core.config import Settings


router = APIRouter(
    tags=["Health"]
)


@router.get("/health")
def health_check(
    settings: Annotated[Settings, Depends(get_app_settings)]
):
    return {
        "status": "healthy",
        "application": settings.app_name,
        "version": settings.app_version,
        "debug": settings.debug
    }
