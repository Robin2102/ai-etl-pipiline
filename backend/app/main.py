"""
AI ETL Pipeline — FastAPI entry point.

Django mental model:
  urls.py          →  APIRouter modules (app/api/routes/*.py)
  views.py         →  route handler functions (thin — delegate to services)
  settings.py      →  app/core/config.py (Pydantic Settings)
  manage.py runserver →  uvicorn app.main:app --reload
  /admin           →  no built-in; use /docs (Swagger) instead
"""

from fastapi import FastAPI

from app.api.routes import health, jobs
from app.core.config import settings

app = FastAPI(
    title="AI ETL Pipeline",
    description="Learn FastAPI while building an AI-assisted data pipeline.",
    version="0.4.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(health.router, tags=["health"])
app.include_router(jobs.router, prefix=settings.api_prefix)
