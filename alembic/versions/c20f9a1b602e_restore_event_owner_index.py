"""Restore the owner index after the local-calendar table rebuild.

Revision ID: c20f9a1b602e
Revises: 9d4a1f0b92c1
"""

from alembic import op

revision = "c20f9a1b602e"
down_revision = "9d4a1f0b92c1"
branch_labels = None
depends_on = None


def upgrade():
    op.create_index("ix_events_owner_id", "events", ["owner_id"])


def downgrade():
    op.drop_index("ix_events_owner_id", table_name="events")
