"""jamb_novel_chapters.summary: a short version of a chapter students can read
instead of (or before) the full text. Guarded/idempotent.

Revision ID: f1b3d5e7a9c2
Revises: e9a1c3e5f7b9
Create Date: 2026-12-02 15:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'f1b3d5e7a9c2'
down_revision = 'e9a1c3e5f7b9'
branch_labels = None
depends_on = None


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return set()


def upgrade():
    cols = _cols('jamb_novel_chapters')
    if cols and 'summary' not in cols:
        op.add_column('jamb_novel_chapters', sa.Column('summary', sa.Text()))


def downgrade():
    if 'summary' in _cols('jamb_novel_chapters'):
        op.drop_column('jamb_novel_chapters', 'summary')
