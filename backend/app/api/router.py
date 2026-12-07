from fastapi import APIRouter
from app.api.routes import documents

api_router = APIRouter(
    prefix="/api/v1"
)


# Register individual feature routers
api_router.include_router(documents.router)
