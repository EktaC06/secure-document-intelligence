
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_db

from app.repositories.document_repository import (
    DocumentRepository,
    SQLAlchemyDocumentRepository
)

from app.services.document_service import DocumentService
from app.services.file_storage import FileStorage
from app.services.text_extraction import TextExtractionService


def get_app_settings() -> Settings:
    return get_settings()


def get_document_repository(
    db: Annotated[Session, Depends(get_db)]
) -> DocumentRepository:

    return SQLAlchemyDocumentRepository(db)


def get_file_storage(
    settings: Annotated[
        Settings,
        Depends(get_app_settings)
    ]
) -> FileStorage:

    return FileStorage(settings)


def get_text_extraction_service() -> TextExtractionService:
    return TextExtractionService()


def get_document_service(
    repository: Annotated[
        DocumentRepository,
        Depends(get_document_repository)
    ],
    file_storage: Annotated[
        FileStorage,
        Depends(get_file_storage)
    ],
    text_extraction: Annotated[
        TextExtractionService,
        Depends(get_text_extraction_service)
    ]
) -> DocumentService:

    return DocumentService(
        repository=repository,
        file_storage=file_storage,
        text_extraction=text_extraction
    )
