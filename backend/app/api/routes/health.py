"""
Health check — your first FastAPI router.

Key FastAPI concepts here:
  - APIRouter: groups related endpoints (like Django urlpatterns include())
  - response_model: Pydantic schema for OpenAPI + validation of the response
  - Automatic /docs generation from type hints
"""

from datetime import datetime, timezone

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()


class HealthResponse(BaseModel):
    """Response schema — Pydantic model (similar to Django REST Framework serializers)."""

    status: str = Field(examples=["ok"])
    service: str
    timestamp: datetime


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Liveness probe. Hit http://localhost:8000/health or see it in /docs.

    `async def` is optional for I/O-bound work; FastAPI supports both sync and async.
    """
    return HealthResponse(
        status="ok",
        service="ai-etl-pipeline-api",
        timestamp=datetime.now(timezone.utc),
    )
