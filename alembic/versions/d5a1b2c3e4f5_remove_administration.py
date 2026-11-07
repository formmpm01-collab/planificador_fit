"""Remove administration and temporary support capabilities.

Revision ID: d5a1b2c3e4f5
Revises: f03d9a5c617b
"""

import sqlalchemy as sa
from alembic import op


revision = "d5a1b2c3e4f5"
down_revision = "f03d9a5c617b"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_column("users", "is_admin")
    op.drop_column("users", "active")
    op.drop_column("auth_sessions", "impersonator_id")


def downgrade():
    op.add_column("users", sa.Column("is_admin", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("users", sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("auth_sessions", sa.Column("impersonator_id", sa.String(length=36), nullable=True))
