"""mock_jamb_exams.review_mode: when students may see the correct answers to a
mock they have submitted ('submit' straight away, 'closed' once the sitting is
closed, 'off' never). Guarded/idempotent.

Revision ID: d8f0b2c4e6a7
Revises: c7e9a1b3d5f6
Create Date: 2026-12-02 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'd8f0b2c4e6a7'
down_revision = 'c7e9a1b3d5f6'
branch_labels = None
depends_on = None


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return set()


def upgrade():
    cols = _cols('mock_jamb_exams')
    if cols and 'review_mode' not in cols:
        op.add_column('mock_jamb_exams', sa.Column('review_mode', sa.String(10), server_default='submit'))


def downgrade():
    if 'review_mode' in _cols('mock_jamb_exams'):
        op.drop_column('mock_jamb_exams', 'review_mode')
