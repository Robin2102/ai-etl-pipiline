"""
Jobs API — Step 2 learning endpoints.

Demonstrates:
  - POST body validation       →  JobCreate
  - Query params + Depends     →  PaginationDep, optional status filter
  - Path params                →  /jobs/{job_id}
  - HTTPException (404)        →  like Django get_object_or_404
  - response_model             →  OpenAPI docs + response validation
"""

from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import JobServiceDep, PaginationDep
from app.models.job import JobStatus
from app.schemas.job import JobCreate, JobListResponse, JobResponse, JobUpdate

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _to_response(job) -> JobResponse:
    return JobResponse.model_validate(job)


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new ETL job",
)
def create_job(payload: JobCreate, service: JobServiceDep) -> JobResponse:
    """
    Register a job before file upload (Step 3 will add multipart upload).

    Try invalid input in /docs — e.g. empty `name` — to see validation errors.
    """
    job = service.create(payload)
    return _to_response(job)


@router.get("", response_model=JobListResponse, summary="List jobs")
def list_jobs(
    service: JobServiceDep,
    pagination: PaginationDep,
    status_filter: Annotated[
        Optional[JobStatus],
        Query(alias="status", description="Filter by job status"),
    ] = None,
) -> JobListResponse:
    jobs, total = service.list(
        skip=pagination.skip,
        limit=pagination.limit,
        status=status_filter,
    )
    return JobListResponse(
        items=[_to_response(job) for job in jobs],
        total=total,
        skip=pagination.skip,
        limit=pagination.limit,
    )


@router.get("/{job_id}", response_model=JobResponse, summary="Get one job")
def get_job(job_id: UUID, service: JobServiceDep) -> JobResponse:
    job = service.get(job_id)
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    return _to_response(job)


@router.patch("/{job_id}", response_model=JobResponse, summary="Update a job")
def update_job(
    job_id: UUID,
    payload: JobUpdate,
    service: JobServiceDep,
) -> JobResponse:
    job = service.update(job_id, payload)
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    return _to_response(job)


@router.delete(
    "/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a job",
)
def delete_job(job_id: UUID, service: JobServiceDep) -> None:
    if not service.delete(job_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
