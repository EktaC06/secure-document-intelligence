
from fastapi import UploadFile

from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentCreate

from app.services.file_storage import (
    FileStorage,
    InvalidDocumentError
)

from app.services.text_extraction import TextExtractionService


class DocumentService:

    def __init__(
        self,
        repository: DocumentRepository,
        file_storage: FileStorage,
        text_extraction: TextExtractionService,
    ):
        self.repository = repository
        self.file_storage = file_storage
        self.text_extraction = text_extraction

    def register_document(self, document: DocumentCreate) -> dict:
        return self.repository.create(document)

    def get_document(self, document_id: str) -> dict | None:
        return self.repository.get_by_id(document_id)

    def get_all_documents(self) -> list[dict]:
        return self.repository.get_all()

    async def upload_document(
        self,
        document: DocumentCreate,
        upload: UploadFile
    ) -> dict:

        stored_file = await self.file_storage.save_upload(upload)

        try:
            # Step 1: Verify the declared type matches the actual file.
            if document.file_type != stored_file.file_type:
                raise InvalidDocumentError(
                    "Declared file type does not match uploaded file"
                )

            # Step 2: Construct the actual path of the stored file.
            file_path = (
                self.file_storage.storage_dir
                / stored_file.stored_filename
            )

            # Step 3: Extract text from the stored file.
            extracted_text = self.text_extraction.extract_text(
                file_path=file_path,
                file_type=stored_file.file_type
            )

            # Step 4: Save metadata and extracted text together.
            document_record = self.repository.create_uploaded_document(
                document=document,
                original_filename=stored_file.original_filename,
                stored_filename=stored_file.stored_filename,
                size_bytes=stored_file.size_bytes,
                extracted_text=extracted_text
            )

            return document_record

        except Exception:
            # Remove the physical file if processing or persistence fails.
            self.file_storage.delete(stored_file.stored_filename)
            raise
