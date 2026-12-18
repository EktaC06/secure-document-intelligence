
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk


class DocumentChunkRepository:

    def __init__(self, db: Session):
        self.db = db

    def save_chunks(
        self,
        document_id: str,
        chunks: list[str],
        embeddings: list[list[float]]
    ) -> list[DocumentChunk]:

        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings must match")

        if any(len(vector) != 384 for vector in embeddings):
            raise ValueError("Embeddings must have 384 dimensions")

        records = [
            DocumentChunk(
                document_id=document_id,
                chunk_index=index,
                chunk_text=chunk,
                embedding=vector
            )
            for index, (chunk, vector) in enumerate(
                zip(chunks, embeddings)
            )
        ]

        try:
            self.db.add_all(records)
            self.db.commit()
            return records

        except Exception:
            self.db.rollback()
            raise

    def replace_chunks(
        self,
        document_id: str,
        chunks: list[str],
        embeddings: list[list[float]]
    ) -> list[DocumentChunk]:

        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings must match")

        if any(len(vector) != 384 for vector in embeddings):
            raise ValueError("Embeddings must have 384 dimensions")

        if any(not chunk.strip() for chunk in chunks):
            raise ValueError("Chunks cannot be empty")

        records = [
            DocumentChunk(
                document_id=document_id,
                chunk_index=index,
                chunk_text=chunk,
                embedding=vector
            )
            for index, (chunk, vector) in enumerate(
                zip(chunks, embeddings)
            )
        ]

        try:
            self.db.execute(
                delete(DocumentChunk).where(
                    DocumentChunk.document_id == document_id
                )
            )

            self.db.add_all(records)
            self.db.commit()

            return records

        except Exception:
            self.db.rollback()
            raise

    def get_chunks_by_document(
        self,
        document_id: str
    ) -> list[DocumentChunk]:

        statement = (
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        )

        return list(self.db.scalars(statement).all())

    def delete_chunks_by_document(
        self,
        document_id: str
    ) -> int:

        try:
            result = self.db.execute(
                delete(DocumentChunk).where(
                    DocumentChunk.document_id == document_id
                )
            )

            self.db.commit()
            return result.rowcount

        except Exception:
            self.db.rollback()
            raise
