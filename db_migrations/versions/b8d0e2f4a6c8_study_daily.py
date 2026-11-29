"""student study area: study_daily (the Daily mix)

One row per student per day: the questions chosen for that day's mix and, once
finished, the score. Guarded/idempotent.

Revision ID: b8d0e2f4a6c8
Revises: a7c9d1e3f5b6
Create Date: 2026-11-29 16:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'b8d0e2f4a6c8'
down_revision = 'a7c9d1e3f5b6'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('study_daily'):
        op.create_table(
            'study_daily',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('day', sa.Date(), nullable=False),
            sa.Column('question_ids', sa.Text()),
            sa.Column('total', sa.Integer()),
            sa.Column('correct', sa.Integer()),
            sa.Column('completed_at', sa.DateTime()),
            sa.Column('created_at', sa.DateTime()),
            sa.UniqueConstraint('student_id', 'day', name='unique_study_daily'),
        )
        op.create_index('ix_study_daily_student_id', 'study_daily', ['student_id'])


def downgrade():
    if _has_table('study_daily'):
        op.drop_table('study_daily')
