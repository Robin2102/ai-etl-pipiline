"""Pydantic schemas for the profiling API response."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ColumnStats(BaseModel):
    min: Optional[Any] = None
    max: Optional[Any] = None
    mean: Optional[Any] = None


class ColumnProfile(BaseModel):
    name: str
    dtype: str = Field(description="Polars dtype, e.g. Utf8, Int64, Float64")
    null_count: int
    null_pct: float
    sample_values: List[Any]
    stats: Optional[ColumnStats] = None


class ProfileResponse(BaseModel):
    job_id: str
    row_count: int
    column_count: int
    columns: List[ColumnProfile]
    # Full dict also stored on the job row for later AI mapping
    cached: bool = Field(
        default=False,
        description="True if returned from DB cache without re-reading the file",
    )
