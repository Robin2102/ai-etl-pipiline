"""
Jobs API — CRUD + file upload (Step 3).

Demonstrates:
  - POST body validation       →  JobCreate
  - Query params + Depends     →  PaginationDep, DB session
  - Path params                →  /jobs/{job_id}
  - Multipart upload           →  UploadFile (Django request.FILES)
  - HTTPException (404)        →  like Django get_object_or_404
"""

from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status

from app.api.deps import JobServiceDep, PaginationDep
from app.models.job import JobStatus
from app.schemas.job import JobCreate, JobListResponse, JobResponse, JobUpdate
from app.schemas.profile import ProfileResponse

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
    """Register a job in PostgreSQL before uploading a file."""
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


@router.post(
    "/{job_id}/upload",
    response_model=JobResponse,
    summary="Upload a source file for a job",
)
def upload_job_file(
    job_id: UUID,
    service: JobServiceDep,
    file: Annotated[UploadFile, File(description="CSV, TSV, XLSX, JSON, or Parquet")],
) -> JobResponse:
    """
    Multipart file upload — Django parallel: request.FILES['file'].

    Saves to storage/raw/{job_id}/data.<ext> and sets status to `uploaded`.
    """
    try:
        job = service.save_upload(job_id, file)
    except ValueError as exc:
        code = str(exc)
        if code == "not_found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job {job_id} not found",
            ) from exc
        if code == "unsupported_format":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported file type. Allowed: .csv, .tsv, .xlsx, .json, .parquet",
            ) from exc
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=code,
        ) from exc
    finally:
        file.file.close()

    return _to_response(job)


@router.get(
    "/{job_id}/profile",
    response_model=ProfileResponse,
    summary="Profile uploaded file (Polars)",
)
def profile_job(
    job_id: UUID,
    service: JobServiceDep,
    refresh: Annotated[
        bool,
        Query(description="Re-read the file even if a cached profile exists"),
    ] = False,
) -> ProfileResponse:
    """
    Step 4 — run Polars against storage/raw/{id}/data.* and return column stats.

    First call computes + caches on upload_jobs.profile_json.
    Later calls return the cache unless refresh=true.
    """
    try:
        result = service.profile_job(job_id, refresh=refresh)
    except ValueError as exc:
        code = str(exc)
        if code == "not_found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job {job_id} not found",
            ) from exc
        if code == "no_file":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Job has no uploaded file yet. Call POST /upload first.",
            ) from exc
        if code == "file_missing":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Stored file is missing on disk.",
            ) from exc
        if code.startswith("unsupported_format"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=code,
            ) from exc
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=code,
        ) from exc

    return ProfileResponse.model_validate(result)
