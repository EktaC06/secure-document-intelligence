
from pathlib import Path

from docx import Document
from pypdf import PdfReader


class TextExtractionError(Exception):
    """Raised when text cannot be extracted from a document."""


class TextExtractionService:

    def extract_text(self, file_path: Path, file_type: str) -> str:
        """
        Extract text from PDF, DOCX, TXT or Markdown files.
        """

        if not file_path.exists() or not file_path.is_file():
            raise TextExtractionError("Document file not found.")

        file_type = file_type.lower().lstrip(".")

        try:
            if file_type == "pdf":
                text = self._extract_pdf(file_path)

            elif file_type == "docx":
                text = self._extract_docx(file_path)

            elif file_type in ("txt", "md"):
                text = file_path.read_text(encoding="utf-8")

            else:
                raise TextExtractionError(
                    f"Unsupported file type: {file_type}"
                )

        except TextExtractionError:
            raise

        except Exception as exc:
            raise TextExtractionError(
                f"Failed to extract text from {file_type.upper()} file."
            ) from exc

        text = text.strip()

        if not text:
            raise TextExtractionError(
                "No readable text found. The document may be empty "
                "or the PDF may contain scanned images requiring OCR."
            )

        return text

    @staticmethod
    def _extract_pdf(file_path: Path) -> str:
        reader = PdfReader(str(file_path))

        pages = []

        for page in reader.pages:
            page_text = page.extract_text() or ""
            pages.append(page_text)

        return "\n\n".join(pages)

    @staticmethod
    def _extract_docx(file_path: Path) -> str:
        document = Document(str(file_path))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        table_rows = []

        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells]
                table_rows.append(" | ".join(cells))

        return "\n".join(paragraphs + table_rows)
