"""
Dependency injection — FastAPI's `Depends()` wiring.

Django parallel:
  - Middleware that attaches things to `request`  →  Depends(get_...)
  - get_object_or_404                           →  service.get + HTTPException
  - DB connection per request                   →  Depends(get_db)
"""

from typing import Annotated

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from app.core.config import Settings, settings
from app.core.database import get_db
from app.services.job_service import JobService


def get_settings() -> Settings:
    return settings


def get_job_service(db: Annotated[Session, Depends(get_db)]) -> JobService:
    return JobService(db)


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
DbDep = Annotated[Session, Depends(get_db)]
JobServiceDep = Annotated[JobService, Depends(get_job_service)]
PaginationDep = Annotated[PaginationParams, Depends()]
