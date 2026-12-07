from app.repositories.document_repository import (
    InMemoryDocumentRepository
)
from app.schemas.document import DocumentCreate
from app.repositories.document_repository import DocumentRepository

class DocumentService:

    def __init__(self, repository: InMemoryDocumentRepository):
        self.repository = repository

    def register_document(
        self,
        document: DocumentCreate
    ) -> dict:

        return self.repository.create(document)

    def get_document(self, document_id: str):

        return self.repository.get_by_id(document_id)

    def get_all_documents(self) -> list:

        return self.repository.get_all()
