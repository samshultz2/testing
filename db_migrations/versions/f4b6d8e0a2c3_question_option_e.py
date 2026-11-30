"""mock_jamb_questions.option_e: older WAEC objective papers had five options
(A–E). Guarded/idempotent.

Revision ID: f4b6d8e0a2c3
Revises: e3a5c7d9f1b2
Create Date: 2026-11-30 05:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'f4b6d8e0a2c3'
down_revision = 'e3a5c7d9f1b2'
branch_labels = None
depends_on = None


def _has_col(table, col):
    try:
        return col in {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return False


def upgrade():
    if not _has_col('mock_jamb_questions', 'option_e'):
        op.add_column('mock_jamb_questions', sa.Column('option_e', sa.String(400)))


def downgrade():
    if _has_col('mock_jamb_questions', 'option_e'):
        op.drop_column('mock_jamb_questions', 'option_e')
