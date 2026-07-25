"""
Business logic for upload jobs — now backed by PostgreSQL.

Django parallel: service layer / managers; views stay thin.
"""

from pathlib import Path
from typing import List, Optional, Tuple
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import UploadJob
from app.models.job import JobStatus
from app.schemas.job import JobCreate, JobUpdate
from app.services.profiler import profile_file

ALLOWED_EXTENSIONS = {
    ".csv": "csv",
    ".tsv": "tsv",
    ".xlsx": "xlsx",
    ".json": "json",
    ".parquet": "parquet",
}


class JobService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, payload: JobCreate) -> UploadJob:
        job = UploadJob(
            name=payload.name,
            description=payload.description,
            source_format=payload.source_format.value,
            status=JobStatus.DRAFT.value,
        )
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def get(self, job_id: UUID) -> Optional[UploadJob]:
        return self.db.get(UploadJob, job_id)

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        status: Optional[JobStatus] = None,
    ) -> Tuple[List[UploadJob], int]:
        stmt = select(UploadJob)
        count_stmt = select(func.count()).select_from(UploadJob)

        if status is not None:
            stmt = stmt.where(UploadJob.status == status.value)
            count_stmt = count_stmt.where(UploadJob.status == status.value)

        total = self.db.scalar(count_stmt) or 0
        jobs = list(
            self.db.scalars(
                stmt.order_by(UploadJob.created_at.desc()).offset(skip).limit(limit)
            ).all()
        )
        return jobs, total

    def update(self, job_id: UUID, payload: JobUpdate) -> Optional[UploadJob]:
        job = self.get(job_id)
        if job is None:
            return None

        if payload.name is not None:
            job.name = payload.name
        if payload.description is not None:
            job.description = payload.description
        if payload.status is not None:
            job.status = payload.status.value

        self.db.commit()
        self.db.refresh(job)
        return job

    def delete(self, job_id: UUID) -> bool:
        job = self.get(job_id)
        if job is None:
            return False

        if job.storage_path:
            path = Path(job.storage_path)
            if path.is_file():
                path.unlink(missing_ok=True)
            parent = path.parent
            if parent.is_dir() and not any(parent.iterdir()):
                parent.rmdir()

        self.db.delete(job)
        self.db.commit()
        return True

    def save_upload(self, job_id: UUID, file: UploadFile) -> UploadJob:
        job = self.get(job_id)
        if job is None:
            raise ValueError("not_found")

        filename = file.filename or "upload.bin"
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise ValueError("unsupported_format")

        detected = ALLOWED_EXTENSIONS[ext]
        # If job was created with a format, keep it unless file clearly differs
        if job.source_format != detected:
            job.source_format = detected

        dest_dir = Path(settings.storage_root) / "raw" / str(job.id)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = dest_dir / f"data{ext}"

        size = 0
        with dest_path.open("wb") as out:
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                out.write(chunk)

        job.original_filename = filename
        job.storage_path = str(dest_path)
        job.file_size_bytes = size
        job.status = JobStatus.UPLOADED.value
        job.profile_json = None  # clear stale profile if re-uploading

        self.db.commit()
        self.db.refresh(job)
        return job

    def profile_job(self, job_id: UUID, *, refresh: bool = False) -> dict:
        """
        Profile the uploaded file with Polars and cache JSON on the job row.

        refresh=False → return cached profile_json if present
        refresh=True  → re-read the file and overwrite cache
        """
        job = self.get(job_id)
        if job is None:
            raise ValueError("not_found")
        if not job.storage_path:
            raise ValueError("no_file")

        if job.profile_json and not refresh:
            return {"job_id": str(job.id), "cached": True, **job.profile_json}

        try:
            profile = profile_file(job.storage_path)
        except FileNotFoundError as exc:
            raise ValueError("file_missing") from exc
        except ValueError as exc:
            raise ValueError(str(exc)) from exc

        job.profile_json = profile
        self.db.commit()
        self.db.refresh(job)
        return {"job_id": str(job.id), "cached": False, **profile}
