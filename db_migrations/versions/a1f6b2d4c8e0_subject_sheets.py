"""Formula / fact sheets per subject (a teacher's own version)

Adds the subject_sheets table. Guarded/idempotent.

Revision ID: a1f6b2d4c8e0
Revises: 9e5a1c3f7d4b
Create Date: 2026-12-24 15:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'a1f6b2d4c8e0'
down_revision = '9e5a1c3f7d4b'
branch_labels = None
depends_on = None


def _has(table):
    try:
        return sa.inspect(op.get_bind()).has_table(table)
    except Exception:
        return False


def upgrade():
    if _has('subject_sheets'):
        return
    op.create_table(
        'subject_sheets',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('subject_id', sa.Integer(), sa.ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('body', sa.Text(), nullable=False, server_default=''),
        sa.Column('status', sa.String(12), nullable=False, server_default='published'),
        sa.Column('updated_by', sa.Integer()),
        sa.Column('updated_at', sa.DateTime()),
    )


def downgrade():
    if _has('subject_sheets'):
        op.drop_table('subject_sheets')
