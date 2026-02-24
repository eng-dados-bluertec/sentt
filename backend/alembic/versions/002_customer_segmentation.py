"""customer_segmentation

Revision ID: 002
Revises: 001
Create Date: 2026-02-18

Drop json tags column, add segmentation varchar column on customers.

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column("customers", "tags")
    op.add_column("customers", sa.Column("segmentation", sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column("customers", "segmentation")
    op.add_column("customers", sa.Column("tags", sa.JSON(), nullable=True))
