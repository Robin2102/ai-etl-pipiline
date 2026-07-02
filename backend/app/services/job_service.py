"""
Business logic for upload jobs.

Routes stay thin; this layer will later talk to PostgreSQL (Step 3).
For now we use an in-memory store so you can learn HTTP patterns first.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple
from uuid import UUID, uuid4

from app.models.job import JobStatus, SourceFormat
from app.schemas.job import JobCreate, JobUpdate


@dataclass
class JobRecord:
    id: UUID
    name: str
    description: Optional[str]
    source_format: SourceFormat
    status: JobStatus
    created_at: datetime
    updated_at: datetime


class JobService:
    def __init__(self) -> None:
        self._jobs: Dict[UUID, JobRecord] = {}

    def create(self, payload: JobCreate) -> JobRecord:
        now = datetime.now(timezone.utc)
        job = JobRecord(
            id=uuid4(),
            name=payload.name,
            description=payload.description,
            source_format=payload.source_format,
            status=JobStatus.DRAFT,
            created_at=now,
            updated_at=now,
        )
        self._jobs[job.id] = job
        return job

    def get(self, job_id: UUID) -> Optional[JobRecord]:
        return self._jobs.get(job_id)

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        status: Optional[JobStatus] = None,
    ) -> Tuple[List[JobRecord], int]:
        jobs = list(self._jobs.values())
        if status is not None:
            jobs = [job for job in jobs if job.status == status]
        jobs.sort(key=lambda job: job.created_at, reverse=True)
        total = len(jobs)
        return jobs[skip : skip + limit], total

    def update(self, job_id: UUID, payload: JobUpdate) -> Optional[JobRecord]:
        job = self._jobs.get(job_id)
        if job is None:
            return None

        if payload.name is not None:
            job.name = payload.name
        if payload.description is not None:
            job.description = payload.description
        if payload.status is not None:
            job.status = payload.status
        job.updated_at = datetime.now(timezone.utc)
        return job

    def delete(self, job_id: UUID) -> bool:
        return self._jobs.pop(job_id, None) is not None
