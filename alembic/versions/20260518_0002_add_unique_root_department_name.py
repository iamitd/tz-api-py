"""add unique root department name

Revision ID: 20260518_0002
Revises: 20260518_0001
Create Date: 2026-05-18
"""

from collections.abc import Sequence

from alembic import op

revision: str = "20260518_0002"
down_revision: str | None = "20260518_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index(
        "ix_departments_unique_root_name",
        "departments",
        ["name"],
        unique=True,
        postgresql_where="parent_id IS NULL",
    )


def downgrade() -> None:
    op.drop_index("ix_departments_unique_root_name", table_name="departments")
