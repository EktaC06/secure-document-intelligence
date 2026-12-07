from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from app.api.deps import get_document_service

from app.schemas.document import (
    DocumentCreate,
    DocumentResponse
)

from app.services.document_service import DocumentService


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def register_document(
    document: DocumentCreate,
    service: Annotated[
        DocumentService,
        Depends(get_document_service)
    ]
):

    return service.register_document(document)


@router.get(
    "/",
    response_model=list[DocumentResponse]
)
def get_all_documents(
    service: Annotated[
        DocumentService,
        Depends(get_document_service)
    ]
):

    return service.get_all_documents()


@router.get(
    "/{document_id}",
    response_model=DocumentResponse
)
def get_document(
    document_id: str,
    service: Annotated[
        DocumentService,
        Depends(get_document_service)
    ]
):

    document = service.get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    return document

