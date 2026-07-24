"""
from app.db import models

Ensures UploadJob is imported so Base.metadata / Alembic see it.
"""

from app.db.models import UploadJob

__all__ = ["UploadJob"]
