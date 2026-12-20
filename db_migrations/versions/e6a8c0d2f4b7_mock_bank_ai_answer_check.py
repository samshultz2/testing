"""Mock JAMB bank: AI answer check verdict on each question

Adds mock_jamb_questions.ai_answer_check / ai_answer / ai_checked_at.
Guarded/idempotent.

Revision ID: e6a8c0d2f4b7
Revises: d5f7a9b1c3e6
Create Date: 2026-12-20 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'e6a8c0d2f4b7'
down_revision = 'd5f7a9b1c3e6'
branch_labels = None
depends_on = None

_COLS = (('ai_answer_check', sa.String(8)), ('ai_answer', sa.String(1)), ('ai_checked_at', sa.DateTime()))


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return None


def upgrade():
    have = _cols('mock_jamb_questions')
    if have is None:
        return
    for name, typ in _COLS:
        if name not in have:
            op.add_column('mock_jamb_questions', sa.Column(name, typ))


def downgrade():
    have = _cols('mock_jamb_questions') or set()
    for name, _typ in reversed(_COLS):
        if name in have:
            op.drop_column('mock_jamb_questions', name)
