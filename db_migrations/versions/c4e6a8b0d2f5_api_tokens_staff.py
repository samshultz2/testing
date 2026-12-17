"""api_tokens.user_id: sign-in tokens for the staff app. Guarded/idempotent.

Revision ID: c4e6a8b0d2f5
Revises: b3d5f7a9c1e2
Create Date: 2026-12-17 14:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'c4e6a8b0d2f5'
down_revision = 'b3d5f7a9c1e2'
branch_labels = None
depends_on = None


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return set()


def upgrade():
    cols = _cols('api_tokens')
    if cols and 'user_id' not in cols:
        op.add_column('api_tokens', sa.Column('user_id', sa.Integer(),
                                              sa.ForeignKey('users.id', ondelete='CASCADE')))
        op.create_index('ix_api_tokens_user_id', 'api_tokens', ['user_id'])


def downgrade():
    if 'user_id' in _cols('api_tokens'):
        op.drop_index('ix_api_tokens_user_id', table_name='api_tokens')
        op.drop_column('api_tokens', 'user_id')
