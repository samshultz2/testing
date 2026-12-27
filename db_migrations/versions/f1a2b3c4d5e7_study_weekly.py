"""student study area: study_weekly (the weekend review)

One row per student per week (the Monday): the questions chosen for that
week's weekend review and, once finished, the score. Guarded/idempotent.

Revision ID: f1a2b3c4d5e7
Revises: e5fa06b8c4d7
Create Date: 2026-12-27 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'f1a2b3c4d5e7'
down_revision = 'e5fa06b8c4d7'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('study_weekly'):
        op.create_table(
            'study_weekly',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
            sa.Column('week', sa.Date(), nullable=False),
            sa.Column('question_ids', sa.Text()),
            sa.Column('total', sa.Integer()),
            sa.Column('correct', sa.Integer()),
            sa.Column('completed_at', sa.DateTime()),
            sa.Column('created_at', sa.DateTime()),
            sa.UniqueConstraint('student_id', 'week', name='unique_study_weekly'),
        )
        op.create_index('ix_study_weekly_student_id', 'study_weekly', ['student_id'])


def downgrade():
    if _has_table('study_weekly'):
        op.drop_table('study_weekly')
