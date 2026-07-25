"""add profile_json to upload_jobs

Revision ID: a4f2c8e91b03
Revises: 1cd1a60154c9
Create Date: 2026-07-25

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "a4f2c8e91b03"
down_revision: Union[str, Sequence[str], None] = "1cd1a60154c9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "upload_jobs",
        sa.Column("profile_json", postgresql.JSONB(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("upload_jobs", "profile_json")
