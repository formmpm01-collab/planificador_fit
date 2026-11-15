"""Durable retries for managed local history erasure."""
from alembic import op
import sqlalchemy as sa

revision = 'fb832107a941'
down_revision = 'f5b281ca92e4'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('erasure_jobs',
                    sa.Column('id', sa.String(36), primary_key=True),
                    sa.Column('subject_id', sa.String(36), nullable=False, unique=True),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False))


def downgrade():
    op.drop_table('erasure_jobs')
