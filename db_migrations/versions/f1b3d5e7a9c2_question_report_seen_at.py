"""Question reports: when the student saw the "your report was fixed" note

Adds question_reports.seen_at. Guarded/idempotent.

Revision ID: f1b3d5e7a9c2
Revises: e6a8c0d2f4b7
Create Date: 2026-12-21 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'f1b3d5e7a9c2'
down_revision = 'e6a8c0d2f4b7'
branch_labels = None
depends_on = None


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return None


def upgrade():
    have = _cols('question_reports')
    if have is not None and 'seen_at' not in have:
        op.add_column('question_reports', sa.Column('seen_at', sa.DateTime()))


def downgrade():
    if 'seen_at' in (_cols('question_reports') or set()):
        op.drop_column('question_reports', 'seen_at')
