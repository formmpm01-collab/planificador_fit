"""Add explicit administrator role and account activation state."""

from alembic import op
import sqlalchemy as sa

revision = "7b829cd02e33"
down_revision = "02e61df410e8"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("is_admin", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("users", sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()))


def downgrade():
    op.drop_column("users", "active")
    op.drop_column("users", "is_admin")
