from typing import Annotated

from fastapi import Depends

from app.core.config import Settings, get_settings

from app.repositories.document_repository import (
    InMemoryDocumentRepository
)

from app.services.document_service import DocumentService


# Application settings dependency
def get_app_settings() -> Settings:
    return get_settings()


# Shared in-memory repository instance
document_repository = InMemoryDocumentRepository()


def get_document_repository() -> InMemoryDocumentRepository:
    return document_repository


# Document service dependency
def get_document_service(
    repository: Annotated[
        InMemoryDocumentRepository,
        Depends(get_document_repository)
    ]
) -> DocumentService:

    return DocumentService(repository)
