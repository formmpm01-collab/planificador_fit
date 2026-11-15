"""Single-use, high-entropy offline recovery credentials."""
from alembic import op
import sqlalchemy as sa

revision = 'f5b281ca92e4'
down_revision = 'd9f51c7e03a4'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('recovery_codes',
                    sa.Column('id', sa.String(36), primary_key=True),
                    sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False, unique=True),
                    sa.Column('code_hash', sa.String(64), nullable=False, unique=True),
                    sa.Column('used_at', sa.DateTime(timezone=True), nullable=True),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False))


def downgrade():
    op.drop_table('recovery_codes')
