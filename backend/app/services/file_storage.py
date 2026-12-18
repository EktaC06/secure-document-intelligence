from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile, BadZipFile

from fastapi import UploadFile

from app.core.config import Settings


class InvalidDocumentError(Exception):
    pass


class DocumentTooLargeError(Exception):
    pass


@dataclass
class StoredFile:
    original_filename: str
    stored_filename: str
    file_type: str
    size_bytes: int


class FileStorage:

    ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "md"}
    CHUNK_SIZE = 64 * 1024

    def __init__(self, settings: Settings):
        self.storage_dir = settings.storage_dir
        self.max_size_bytes = settings.max_upload_size_mb * 1024 * 1024

    def _validate_content(self, file_path: Path, file_type: str) -> None:

        if file_type == "pdf":

            with file_path.open("rb") as file:
                signature = file.read(5)

            if signature != b"%PDF-":
                raise InvalidDocumentError("Invalid PDF file content")

        elif file_type == "docx":

            try:
                with ZipFile(file_path) as archive:

                    names = set(archive.namelist())

                    required_files = {
                        "[Content_Types].xml",
                        "word/document.xml"
                    }

                    if not required_files.issubset(names):
                        raise InvalidDocumentError(
                            "Invalid DOCX document structure"
                        )

                    if archive.testzip() is not None:
                        raise InvalidDocumentError(
                            "Corrupted DOCX file"
                        )

            except BadZipFile:
                raise InvalidDocumentError("Invalid DOCX file content")

        elif file_type in {"txt", "md"}:

            content = file_path.read_bytes()

            if b"\x00" in content:
                raise InvalidDocumentError(
                    "Binary content is not allowed"
                )

            try:
                content.decode("utf-8-sig")
            except UnicodeDecodeError:
                raise InvalidDocumentError(
                    "Text files must use UTF-8 encoding"
                )

    async def save_upload(self, upload: UploadFile) -> StoredFile:

        raw_filename = upload.filename or ""

        original_filename = (
            raw_filename.replace("\\", "/").rsplit("/", 1)[-1]
        )

        if not original_filename or original_filename in {".", ".."}:
            raise InvalidDocumentError("Invalid filename")

        file_type = Path(original_filename).suffix.lower().lstrip(".")

        if file_type not in self.ALLOWED_EXTENSIONS:
            raise InvalidDocumentError("Unsupported file extension")

        self.storage_dir.mkdir(parents=True, exist_ok=True)

        unique_id = uuid4().hex

        stored_filename = f"{unique_id}.{file_type}"
        temp_path = self.storage_dir / f".{unique_id}.part"
        final_path = self.storage_dir / stored_filename

        total_size = 0

        try:

            with temp_path.open("xb") as destination:

                while True:

                    chunk = await upload.read(self.CHUNK_SIZE)

                    if not chunk:
                        break

                    total_size += len(chunk)

                    if total_size > self.max_size_bytes:
                        raise DocumentTooLargeError(
                            "File exceeds maximum upload size"
                        )

                    destination.write(chunk)

            if total_size == 0:
                raise InvalidDocumentError("Empty files are not allowed")

            self._validate_content(temp_path, file_type)

            temp_path.replace(final_path)

            return StoredFile(
                original_filename=original_filename,
                stored_filename=stored_filename,
                file_type=file_type,
                size_bytes=total_size
            )

        except Exception:
            temp_path.unlink(missing_ok=True)
            raise

    def delete(self, stored_filename: str) -> None:

        if (
            not stored_filename
            or "/" in stored_filename
            or "\\" in stored_filename
            or Path(stored_filename).name != stored_filename
        ):
            raise InvalidDocumentError("Invalid stored filename")

        file_path = self.storage_dir / stored_filename
        file_path.unlink(missing_ok=True)