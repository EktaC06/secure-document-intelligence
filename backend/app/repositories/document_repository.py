from datetime import datetime, timezone
from uuid import uuid4
from app.schemas.document import DocumentCreate
from typing import Protocol

class DocumentRepository(Protocol):

    def create(self, document: DocumentCreate) -> dict:
        ...

    def get_by_id(self, document_id: str) -> dict | None:
        ...

    def get_all(self) -> list[dict]:
        ...

class InMemoryDocumentRepository:

    def __init__(self):
        self._documents = {}

    def create(self, document: DocumentCreate) -> dict:

        document_record = {
            "id": str(uuid4()),
            **document.model_dump(),
            "status": "registered",
            "created_at": datetime.now(timezone.utc)
        }

        self._documents[document_record["id"]] = document_record

        return document_record.copy()

    def get_by_id(self, document_id: str):

        return self._documents.get(document_id)

    def get_all(self) -> list:

        return [
            document.copy()
            for document in self._documents.values()
        ]