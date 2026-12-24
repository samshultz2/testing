"""Study badges earned by students

Adds the study_badges table. Guarded/idempotent.

Revision ID: b2c7d3e5f9a1
Revises: a1f6b2d4c8e0
Create Date: 2026-12-24 16:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'b2c7d3e5f9a1'
down_revision = 'a1f6b2d4c8e0'
branch_labels = None
depends_on = None


def _has(table):
    try:
        return sa.inspect(op.get_bind()).has_table(table)
    except Exception:
        return False


def upgrade():
    if _has('study_badges'):
        return
    op.create_table(
        'study_badges',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
        sa.Column('key', sa.String(40), nullable=False),
        sa.Column('earned_at', sa.DateTime()),
        sa.Column('seen', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.UniqueConstraint('student_id', 'key', name='uq_study_badge'),
    )
    op.create_index('ix_study_badges_student_id', 'study_badges', ['student_id'])


def downgrade():
    if _has('study_badges'):
        op.drop_table('study_badges')
