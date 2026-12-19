"""api_tokens.push_token: the staff app's phone push token. Guarded/idempotent.

Revision ID: d5f7a9b1c3e6
Revises: c4e6a8b0d2f5
Create Date: 2026-12-19 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'd5f7a9b1c3e6'
down_revision = 'c4e6a8b0d2f5'
branch_labels = None
depends_on = None


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return set()


def upgrade():
    cols = _cols('api_tokens')
    if cols and 'push_token' not in cols:
        op.add_column('api_tokens', sa.Column('push_token', sa.String(200)))
        op.create_index('ix_api_tokens_push_token', 'api_tokens', ['push_token'])


def downgrade():
    if 'push_token' in _cols('api_tokens'):
        op.drop_index('ix_api_tokens_push_token', table_name='api_tokens')
        op.drop_column('api_tokens', 'push_token')
