"""Study reminders: a switch for the app's reminders and nudges

Adds study_prefs.nudges. Guarded/idempotent.

Revision ID: d4e9f5a7b3c6
Revises: c3d8e4f6a2b5
Create Date: 2026-12-24 20:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'd4e9f5a7b3c6'
down_revision = 'c3d8e4f6a2b5'
branch_labels = None
depends_on = None


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return None


def upgrade():
    cols = _cols('study_prefs')
    if cols is None or 'nudges' in cols:
        return
    op.add_column('study_prefs', sa.Column('nudges', sa.Boolean(), nullable=True, server_default=sa.true()))


def downgrade():
    cols = _cols('study_prefs')
    if cols and 'nudges' in cols:
        op.drop_column('study_prefs', 'nudges')
