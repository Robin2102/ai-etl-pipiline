"""Domain enums — database models come in Step 3 (SQLAlchemy)."""

from enum import Enum


class JobStatus(str, Enum):
    """Lifecycle of an ETL upload job."""

    DRAFT = "draft"
    UPLOADED = "uploaded"
    CONFIGURED = "configured"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class SourceFormat(str, Enum):
    CSV = "csv"
    TSV = "tsv"
    XLSX = "xlsx"
    JSON = "json"
    PARQUET = "parquet"
