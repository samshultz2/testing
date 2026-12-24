"""Practice papers: seconds spent on each question (time report)

Adds the study_paper_times table. Guarded/idempotent.

Revision ID: 9e5a1c3f7d4b
Revises: 8d4f0b2e6c3a
Create Date: 2026-12-24 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = '9e5a1c3f7d4b'
down_revision = '8d4f0b2e6c3a'
branch_labels = None
depends_on = None


def _has(table):
    try:
        return sa.inspect(op.get_bind()).has_table(table)
    except Exception:
        return False


def upgrade():
    if _has('study_paper_times'):
        return
    op.create_table(
        'study_paper_times',
        sa.Column('paper_id', sa.Integer(), sa.ForeignKey('study_papers.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('data', sa.Text(), nullable=False, server_default='{}'),
    )


def downgrade():
    if _has('study_paper_times'):
        op.drop_table('study_paper_times')
