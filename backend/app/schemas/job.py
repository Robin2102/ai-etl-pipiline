"""Request/response schemas — Pydantic models for the HTTP layer."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.job import JobStatus, SourceFormat


class JobCreate(BaseModel):
    """POST body — FastAPI validates this before your handler runs."""

    name: str = Field(min_length=1, max_length=200, examples=["Q1 bank statement"])
    description: Optional[str] = Field(default=None, max_length=2000)
    source_format: SourceFormat = Field(examples=[SourceFormat.CSV])


class JobUpdate(BaseModel):
    """PATCH body — all fields optional (partial update)."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[JobStatus] = None


class JobResponse(BaseModel):
    """What we return to clients — includes server-generated fields."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str]
    source_format: SourceFormat
    status: JobStatus
    original_filename: Optional[str] = None
    storage_path: Optional[str] = None
    file_size_bytes: Optional[int] = None
    profile_json: Optional[dict] = None
    created_at: datetime
    updated_at: datetime


class JobListResponse(BaseModel):
    """Paginated list wrapper — common API pattern."""

    items: List[JobResponse]
    total: int
    skip: int
    limit: int
