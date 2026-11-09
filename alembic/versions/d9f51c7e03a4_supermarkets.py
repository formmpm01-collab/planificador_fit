"""Keep the supermarket in lists and immutable purchase history."""
from alembic import op
import sqlalchemy as sa
revision = 'd9f51c7e03a4'
down_revision = 'c8e40b6d92f3'
branch_labels = None
depends_on = None


def upgrade():
    for table in ('shopping_items', 'shopping_purchases'):
        op.add_column(table, sa.Column('supermarket', sa.String(120), nullable=False, server_default=''))
        with op.batch_alter_table(table) as batch:
            batch.alter_column('supermarket', server_default=None)


def downgrade():
    for table in ('shopping_items', 'shopping_purchases'):
        with op.batch_alter_table(table) as batch:
            batch.drop_column('supermarket')
