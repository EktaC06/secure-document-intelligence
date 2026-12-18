from typing import Protocol
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.document import Document
from app.models.document_content import DocumentContent
from app.schemas.document import DocumentCreate


class DocumentRepository(Protocol):

    def create(self, document: DocumentCreate) -> dict:
        ...

    def create_uploaded_document(
        self,
        document: DocumentCreate,
        original_filename: str,
        stored_filename: str,
        size_bytes: int,
        extracted_text: str,
    ) -> dict:
        ...

    def get_by_id(self, document_id: str) -> dict | None:
        ...

    def get_all(self) -> list[dict]:
        ...


class SQLAlchemyDocumentRepository:

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _to_dict(document: Document) -> dict:
        return {
            "id": document.id,
            "title": document.title,
            "description": document.description,
            "file_type": document.file_type,
            "status": document.status,
            "original_filename": document.original_filename,
            "stored_filename": document.stored_filename,
            "size_bytes": document.size_bytes,
            "created_at": document.created_at,
        }

    def create(self, document: DocumentCreate) -> dict:
        db_document = Document(
            **document.model_dump(),
            status="registered"
        )

        try:
            self.db.add(db_document)
            self.db.commit()
            self.db.refresh(db_document)

            return self._to_dict(db_document)

        except Exception:
            self.db.rollback()
            raise

    def create_uploaded_document(
        self,
        document: DocumentCreate,
        original_filename: str,
        stored_filename: str,
        size_bytes: int,
        extracted_text: str,
    ) -> dict:

        db_document = Document(
            **document.model_dump(),
            original_filename=original_filename,
            stored_filename=stored_filename,
            size_bytes=size_bytes,
            status="processed"
        )

        try:
            # Insert the document first to generate its ID.
            self.db.add(db_document)
            self.db.flush()

            # Store extracted text using the generated document ID.
            db_content = DocumentContent(
                document_id=db_document.id,
                extracted_text=extracted_text,
            )

            self.db.add(db_content)

            # Both records are committed together.
            self.db.commit()
            self.db.refresh(db_document)

            return self._to_dict(db_document)

        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, document_id: str) -> dict | None:
        statement = select(Document).where(
            Document.id == document_id
        )

        document = self.db.scalar(statement)

        if document is None:
            return None

        return self._to_dict(document)

    def get_all(self) -> list[dict]:
        statement = select(Document).order_by(
            Document.created_at.desc()
        )

        documents = self.db.scalars(statement).all()

        return [
            self._to_dict(document)
            for document in documents
        ]
