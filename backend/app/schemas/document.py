from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class DocumentCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=3, max_length=100)

    description: str = Field(default="", max_length=500)

    file_type: Literal["pdf", "docx", "txt", "md"]


class DocumentResponse(BaseModel):

    id: str
    title: str
    description: str
    file_type: str
    status: str
    created_at: datetime

    original_filename: str | None = None
    size_bytes: int | None = None