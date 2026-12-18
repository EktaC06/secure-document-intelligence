
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document_content import DocumentContent
from app.repositories.document_chunk_repository import (
    DocumentChunkRepository
)
from app.services.chunking import TextChunker
from app.services.embedding import EmbeddingService


class DocumentProcessingService:

    def __init__(
        self,
        db: Session,
        chunker: TextChunker,
        embedding_service: EmbeddingService
    ):
        self.db = db
        self.chunker = chunker
        self.embedding_service = embedding_service

        self.chunk_repository = DocumentChunkRepository(db)

    def process_document(self, document_id: str) -> dict:

        statement = select(DocumentContent).where(
            DocumentContent.document_id == document_id
        )

        document_content = self.db.scalar(statement)

        if document_content is None:
            raise ValueError("Document content not found")

        extracted_text = document_content.extracted_text

        if not extracted_text or not extracted_text.strip():
            raise ValueError("Document contains no extractable text")

        chunks = self.chunker.split_text(extracted_text)

        if not chunks:
            raise ValueError("No chunks generated")

        embeddings = self.embedding_service.embed_texts(chunks)

        saved_chunks = self.chunk_repository.replace_chunks(
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings
        )

        return {
            "document_id": document_id,
            "total_chunks": len(saved_chunks),
            "embedding_dimensions": 384,
            "status": "processed"
        }
