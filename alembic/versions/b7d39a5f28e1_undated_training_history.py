"""Preserve imported training logs without inventing dates or durations."""

from alembic import op
import sqlalchemy as sa

revision = "b7d39a5f28e1"
down_revision = "a6f43d8b7c21"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("workouts") as batch:
        batch.alter_column("occurred_at", existing_type=sa.DateTime(timezone=True), nullable=True)
        batch.alter_column("duration_minutes", existing_type=sa.Integer(), nullable=True)


def downgrade():
    count = op.get_bind().scalar(sa.text(
        "SELECT count(*) FROM workouts WHERE occurred_at IS NULL OR duration_minutes IS NULL"
    ))
    if count:
        raise RuntimeError("Completa las fechas y duraciones de las sesiones antes de revertir esta migración")
    with op.batch_alter_table("workouts") as batch:
        batch.alter_column("occurred_at", existing_type=sa.DateTime(timezone=True), nullable=False)
        batch.alter_column("duration_minutes", existing_type=sa.Integer(), nullable=False)
