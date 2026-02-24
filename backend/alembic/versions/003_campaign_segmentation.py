"""campaign_segmentation

Revision ID: 003
Revises: 002
Create Date: 2026-02-19

Rename audience_tags to audience_segmentation on campaigns, change type to String.

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column("campaigns", "audience_tags")
    op.add_column("campaigns", sa.Column("audience_segmentation", sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column("campaigns", "audience_segmentation")
    op.add_column("campaigns", sa.Column("audience_tags", sa.JSON(), nullable=True))
