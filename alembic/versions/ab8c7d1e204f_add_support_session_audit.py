"""Track the originating administrator for temporary support sessions.

Revision ID: ab8c7d1e204f
Revises: e41a7d2c603f
"""

import sqlalchemy as sa
from alembic import op

revision = "ab8c7d1e204f"
down_revision = "e41a7d2c603f"
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    columns = {column["name"] for column in inspector.get_columns("auth_sessions")}
    if "impersonator_id" not in columns:
        op.add_column("auth_sessions", sa.Column("impersonator_id", sa.String(length=36), nullable=True))


def downgrade():
    op.drop_column("auth_sessions", "impersonator_id")
