"""Study notes: a text size each student picks, remembered on every device

Adds study_prefs.note_size (percent). Guarded/idempotent.

Revision ID: c8e2a4b6d0f3
Revises: b7d1f3a5c9e2
Create Date: 2027-01-01 14:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'c8e2a4b6d0f3'
down_revision = 'b7d1f3a5c9e2'
branch_labels = None
depends_on = None


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return None


def upgrade():
    cols = _cols('study_prefs')
    if cols is None or 'note_size' in cols:
        return
    op.add_column('study_prefs', sa.Column('note_size', sa.Integer(), nullable=True))


def downgrade():
    cols = _cols('study_prefs')
    if cols and 'note_size' in cols:
        op.drop_column('study_prefs', 'note_size')
