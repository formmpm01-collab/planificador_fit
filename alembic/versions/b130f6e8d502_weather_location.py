"""Persist only the chosen municipality, never geographic coordinates."""

from alembic import op
import sqlalchemy as sa

revision = "b130f6e8d502"
down_revision = "a120e6d9c401"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("weather_municipality", sa.String(5), nullable=True))
    op.add_column("users", sa.Column("weather_version", sa.Integer(), server_default="0", nullable=False))


def downgrade():
    op.drop_column("users", "weather_version")
    op.drop_column("users", "weather_municipality")
