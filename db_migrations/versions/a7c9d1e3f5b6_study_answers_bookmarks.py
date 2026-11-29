"""student study area: study_answers + study_bookmarks

Students study past questions in the portal; their tries (for accuracy per
topic and "my mistakes") and saved questions live here. Guarded/idempotent.

Revision ID: a7c9d1e3f5b6
Revises: f6a8b0c2d4e5
Create Date: 2026-11-29 14:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'a7c9d1e3f5b6'
down_revision = 'f6a8b0c2d4e5'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('study_answers'):
        op.create_table(
            'study_answers',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('subject_id', sa.Integer()),
            sa.Column('selected', sa.String(1)),
            sa.Column('is_correct', sa.Boolean(), server_default=sa.false()),
            sa.Column('mode', sa.String(10)),
            sa.Column('created_at', sa.DateTime()),
        )
        op.create_index('ix_study_answers_student_id', 'study_answers', ['student_id'])
        op.create_index('ix_study_answers_question_id', 'study_answers', ['question_id'])
        op.create_index('ix_study_answers_subject_id', 'study_answers', ['subject_id'])
        op.create_index('ix_study_answers_created_at', 'study_answers', ['created_at'])
    if not _has_table('study_bookmarks'):
        op.create_table(
            'study_bookmarks',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('created_at', sa.DateTime()),
            sa.UniqueConstraint('student_id', 'question_id', name='unique_study_bookmark'),
        )
        op.create_index('ix_study_bookmarks_student_id', 'study_bookmarks', ['student_id'])


def downgrade():
    if _has_table('study_bookmarks'):
        op.drop_table('study_bookmarks')
    if _has_table('study_answers'):
        op.drop_table('study_answers')
