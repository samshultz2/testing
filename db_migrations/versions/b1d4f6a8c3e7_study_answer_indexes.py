"""Study answers: indexes for one student's answers by subject, by question
and by date (the study screens ask for these on every open).

Guarded/idempotent.

Revision ID: b1d4f6a8c3e7
Revises: a9c3e5d7f1b2
Create Date: 2026-12-28 20:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'b1d4f6a8c3e7'
down_revision = 'a9c3e5d7f1b2'
branch_labels = None
depends_on = None

_IDX = {
    'ix_study_answers_student_subject_time': ['student_id', 'subject_id', 'created_at'],
    'ix_study_answers_student_question': ['student_id', 'question_id'],
    'ix_study_answers_student_time': ['student_id', 'created_at'],
}


def _have():
    try:
        insp = sa.inspect(op.get_bind())
        if 'study_answers' not in insp.get_table_names():
            return None
        return {i['name'] for i in insp.get_indexes('study_answers')}
    except Exception:
        return None


def upgrade():
    have = _have()
    if have is None:
        return
    for name, cols in _IDX.items():
        if name not in have:
            op.create_index(name, 'study_answers', cols)


def downgrade():
    have = _have() or set()
    for name in _IDX:
        if name in have:
            op.drop_index(name, table_name='study_answers')
