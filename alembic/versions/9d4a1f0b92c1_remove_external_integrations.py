"""Remove OpenAI chat and Google Calendar synchronization storage.

Revision ID: 9d4a1f0b92c1
Revises: 7b829cd02e33
"""

from alembic import op
import sqlalchemy as sa

revision = "9d4a1f0b92c1"
down_revision = "7b829cd02e33"
branch_labels = None
depends_on = None


def upgrade():
    # Event rows are retained as local events. Recreating the table works on
    # SQLite and PostgreSQL and removes the anonymous legacy unique constraint.
    op.drop_table("sync_conflicts")
    op.drop_table("sync_jobs")
    op.create_table(
        "events_local",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("notes", sa.Text(), nullable=False),
        sa.Column("location", sa.String(300), nullable=False),
        sa.Column("start_at", sa.DateTime(timezone=True)),
        sa.Column("end_at", sa.DateTime(timezone=True)),
        sa.Column("start_date", sa.Date()),
        sa.Column("end_date", sa.Date()),
        sa.Column("timezone", sa.String(80), nullable=False),
        sa.Column("recurrence", sa.JSON(), nullable=False),
        sa.Column("shared_with", sa.String(36), sa.ForeignKey("users.id")),
        sa.Column("deleted", sa.Boolean(), nullable=False),
    )
    op.execute(
        "INSERT INTO events_local (id, owner_id, version, created_at, updated_at, title, notes, location, "
        "start_at, end_at, start_date, end_date, timezone, recurrence, shared_with, deleted) "
        "SELECT id, owner_id, version, created_at, updated_at, title, notes, location, start_at, end_at, "
        "start_date, end_date, timezone, recurrence, shared_with, deleted FROM events"
    )
    op.drop_table("events")
    op.rename_table("events_local", "events")
    op.create_index("ix_events_owner_start", "events", ["owner_id", "start_at"])
    op.create_index("ix_events_start_at", "events", ["start_at"])

    op.drop_table("google_calendars")
    op.drop_table("calendar_connections")
    op.drop_table("oauth_states")
    op.drop_table("idempotency")
    op.drop_table("chat_messages")
    op.drop_table("ai_usage")
    op.drop_table("briefings")
    op.drop_table("leases")


def downgrade():
    raise NotImplementedError("La retirada de integraciones externas no es reversible")
