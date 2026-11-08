"""Personal goals, habit check-ins, favorites and idempotent operations."""

from alembic import op
import sqlalchemy as sa

revision = "a6f43d8b7c21"
down_revision = "d5a1b2c3e4f5"
branch_labels = None
depends_on = None


def owned_columns():
    return [
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    ]


def upgrade():
    op.create_table(
        "personal_settings",
        *owned_columns(),
        sa.Column("data", sa.JSON(), nullable=False),
        sa.UniqueConstraint("owner_id"),
    )
    op.create_table(
        "habit_checkins",
        *owned_columns(),
        sa.Column("habit_id", sa.String(50), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("done", sa.Boolean(), nullable=False),
        sa.UniqueConstraint("owner_id", "habit_id", "date"),
    )
    op.create_table(
        "favorites",
        *owned_columns(),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("kind", sa.String(30), nullable=False),
        sa.Column("data", sa.JSON(), nullable=False),
    )
    op.create_table(
        "reminders",
        *owned_columns(),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("remind_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("repeat", sa.String(10), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
    )
    op.create_table(
        "personal_operations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("key", sa.String(160), nullable=False),
        sa.Column("fingerprint", sa.String(64), nullable=False),
        sa.Column("result", sa.JSON(), nullable=False),
        sa.UniqueConstraint("owner_id", "key"),
    )
    for table in ("personal_settings", "habit_checkins", "favorites", "personal_operations", "reminders"):
        op.create_index("ix_" + table + "_owner_id", table, ["owner_id"])


def downgrade():
    for table in ("personal_operations", "reminders", "favorites", "habit_checkins", "personal_settings"):
        op.drop_table(table)
