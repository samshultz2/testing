"""Recent scores: the questions of each finished set, for its review

Adds study_rounds.question_ids. Guarded/idempotent.

Revision ID: a9c3e5d7f1b2
Revises: e6f7a8b0c1d2
Create Date: 2026-12-28 16:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'a9c3e5d7f1b2'
down_revision = 'e6f7a8b0c1d2'
branch_labels = None
depends_on = None


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return None


def upgrade():
    cols = _cols('study_rounds')
    if cols is None or 'question_ids' in cols:
        return
    op.add_column('study_rounds', sa.Column('question_ids', sa.Text(), nullable=True))


def downgrade():
    cols = _cols('study_rounds')
    if cols and 'question_ids' in cols:
        op.drop_column('study_rounds', 'question_ids')
