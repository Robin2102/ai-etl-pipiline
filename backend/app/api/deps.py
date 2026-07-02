"""
Dependency injection — FastAPI's `Depends()` wiring.

Django parallel:
  - Middleware that attaches things to `request`  →  Depends(get_...)
  - get_object_or_404                           →  service.get + HTTPException

FastAPI resolves dependencies automatically and caches them per request.
"""

from typing import Annotated

from fastapi import Depends, Query

from app.core.config import Settings, settings
from app.services.job_service import JobService

# One in-memory store for dev (replaced by DB session in Step 3)
_job_service = JobService()


def get_settings() -> Settings:
    return settings


def get_job_service() -> JobService:
    return _job_service


class PaginationParams:
    """Reusable query-param dependency — skip/limit pagination."""

    def __init__(
        self,
        skip: Annotated[int, Query(ge=0, description="Rows to skip")] = 0,
        limit: Annotated[
            int, Query(ge=1, le=100, description="Max rows to return")
        ] = 20,
    ) -> None:
        self.skip = skip
        self.limit = limit


SettingsDep = Annotated[Settings, Depends(get_settings)]
JobServiceDep = Annotated[JobService, Depends(get_job_service)]
PaginationDep = Annotated[PaginationParams, Depends()]
