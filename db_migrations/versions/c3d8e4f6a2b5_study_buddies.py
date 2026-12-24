"""Study with a friend: pairs of classmates

Adds the study_buddies table. Guarded/idempotent.

Revision ID: c3d8e4f6a2b5
Revises: b2c7d3e5f9a1
Create Date: 2026-12-24 17:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'c3d8e4f6a2b5'
down_revision = 'b2c7d3e5f9a1'
branch_labels = None
depends_on = None


def _has(table):
    try:
        return sa.inspect(op.get_bind()).has_table(table)
    except Exception:
        return False


def upgrade():
    if _has('study_buddies'):
        return
    op.create_table(
        'study_buddies',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('from_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
        sa.Column('to_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
        sa.Column('status', sa.String(10), nullable=False, server_default='pending'),
        sa.Column('created_at', sa.DateTime()),
        sa.Column('accepted_at', sa.DateTime()),
        sa.UniqueConstraint('from_id', 'to_id', name='uq_study_buddy'),
    )
    op.create_index('ix_study_buddies_from_id', 'study_buddies', ['from_id'])
    op.create_index('ix_study_buddies_to_id', 'study_buddies', ['to_id'])


def downgrade():
    if _has('study_buddies'):
        op.drop_table('study_buddies')
