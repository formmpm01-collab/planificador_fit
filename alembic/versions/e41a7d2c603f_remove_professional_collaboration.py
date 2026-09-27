"""Remove professional-client collaboration for personal-only FitLife.

Revision ID: e41a7d2c603f
Revises: c20f9a1b602e
"""

from alembic import op
import sqlalchemy as sa

revision = "e41a7d2c603f"
down_revision = "c20f9a1b602e"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    # A failed SQLite batch migration can leave one of Alembic's disposable
    # staging tables behind. It is never application data, so remove it
    # before applying this idempotent cleanup migration.
    if bind.dialect.name == "sqlite":
        for table in ("_alembic_tmp_events", "_alembic_tmp_routines", "_alembic_tmp_diets", "_alembic_tmp_users"):
            if table in tables:
                op.drop_table(table)
        inspector = sa.inspect(bind)
        tables = set(inspector.get_table_names())
    for table in ("links", "notifications"):
        if table in tables:
            op.drop_table(table)
    if "shared_with" in {column["name"] for column in inspector.get_columns("events")}:
        if bind.dialect.name == "sqlite":
            with op.batch_alter_table("events", recreate="always") as batch:
                batch.drop_column("shared_with")
        else:
            op.drop_column("events", "shared_with")
    for table in ("routines", "diets"):
        columns = {column["name"] for column in inspector.get_columns(table)}
        if columns & {"author_id", "source"}:
            if bind.dialect.name == "sqlite":
                with op.batch_alter_table(table, recreate="always") as batch:
                    if "author_id" in columns:
                        batch.drop_column("author_id")
                    if "source" in columns:
                        batch.drop_column("source")
            else:
                if "author_id" in columns:
                    op.drop_column(table, "author_id")
                if "source" in columns:
                    op.drop_column(table, "source")
    if "professional" in {column["name"] for column in inspector.get_columns("users")}:
        op.drop_column("users", "professional")


def downgrade():
    raise NotImplementedError("La retirada de colaboración profesional no es reversible")
