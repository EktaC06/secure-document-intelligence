from typing import Annotated, Literal
from app.services.text_extraction import TextExtractionError

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status
)

from app.api.deps import get_document_service

from app.schemas.document import (
    DocumentCreate,
    DocumentResponse
)

from app.services.document_service import DocumentService

from app.services.file_storage import (
    InvalidDocumentError,
    DocumentTooLargeError
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_document(
    document: DocumentCreate,
    service: Annotated[
        DocumentService,
        Depends(get_document_service)
    ]
):
    return service.register_document(document)


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_document(
    title: Annotated[
        str,
        Form(min_length=3, max_length=100)
    ],
    file_type: Annotated[
        Literal["pdf", "docx", "txt", "md"],
        Form()
    ],
    file: Annotated[
        UploadFile,
        File()
    ],
    service: Annotated[
        DocumentService,
        Depends(get_document_service)
    ],
    description: Annotated[
        str,
        Form(max_length=500)
    ] = ""
):

    document = DocumentCreate(
        title=title,
        description=description,
        file_type=file_type
    )

    try:

        return await service.upload_document(
            document=document,
            upload=file
        )

    except DocumentTooLargeError as error:

        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=str(error)
        )

    except InvalidDocumentError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )
    except TextExtractionError as error:
        raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail=str(error)
     )
    finally:
        await file.close()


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