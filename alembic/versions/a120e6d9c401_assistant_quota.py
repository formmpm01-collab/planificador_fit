"""Private provider credentials and durable five-question allowance per account."""
from alembic import op
import sqlalchemy as sa

revision = 'a120e6d9c401'
down_revision = 'fb832107a941'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('assistant_accounts',
                    sa.Column('owner_id', sa.String(36), sa.ForeignKey('users.id'), primary_key=True),
                    sa.Column('key_cipher', sa.Text(), nullable=True),
                    sa.Column('used', sa.Integer(), nullable=False),
                    sa.CheckConstraint('used >= 0 AND used <= 5', name='ck_assistant_quota'))
    op.create_table('assistant_questions',
                    sa.Column('owner_id', sa.String(36), sa.ForeignKey('users.id'), primary_key=True),
                    sa.Column('request_id', sa.String(36), primary_key=True),
                    sa.Column('fingerprint', sa.String(64), nullable=False),
                    sa.Column('status', sa.String(16), nullable=False),
                    sa.Column('answer_cipher', sa.Text(), nullable=True),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False))


def downgrade():
    op.drop_table('assistant_questions')
    op.drop_table('assistant_accounts')
