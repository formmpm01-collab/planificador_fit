"""Persist unfinished guided training sessions."""
from alembic import op
import sqlalchemy as sa

revision = 'c8e40b6d92f3'
down_revision = 'b7d39a5f28e1'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('training_sessions',
                    sa.Column('id', sa.String(36), primary_key=True),
                    sa.Column('owner_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False),
                    sa.Column('version', sa.Integer(), nullable=False),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
                    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
                    sa.Column('day', sa.Integer(), nullable=False),
                    sa.Column('data', sa.JSON(), nullable=False),
                    sa.Column('finished', sa.Boolean(), nullable=False),
                    sa.Column('result', sa.JSON(), nullable=True))
    op.create_index('ix_training_sessions_owner_id', 'training_sessions', ['owner_id'])


def downgrade():
    op.drop_table('training_sessions')
