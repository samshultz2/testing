"""number variants: question_templates and question_variant_answers

question_templates: a calculation question's number template (read from its
worked solution, or written by a teacher). question_variant_answers: which
answers were given on a variant (new numbers), so they count as fresh.
Guarded/idempotent (both are also created on first use).

Revision ID: c4d5e6f7a8b0
Revises: f1a2b3c4d5e7
Create Date: 2026-12-27 18:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'c4d5e6f7a8b0'
down_revision = 'f1a2b3c4d5e7'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('question_templates'):
        op.create_table(
            'question_templates',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                      nullable=False, unique=True),
            sa.Column('subject_id', sa.Integer()),
            sa.Column('data', sa.Text()),
            sa.Column('status', sa.String(10)),
            sa.Column('source', sa.String(10)),
            sa.Column('created_at', sa.DateTime()),
            sa.Column('updated_at', sa.DateTime()),
        )
        op.create_index('ix_question_templates_subject_id', 'question_templates', ['subject_id'])
        op.create_index('ix_question_templates_status', 'question_templates', ['status'])
    if not _has_table('question_variant_answers'):
        op.create_table(
            'question_variant_answers',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
            sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('answer_id', sa.Integer(), sa.ForeignKey('study_answers.id', ondelete='CASCADE')),
            sa.Column('seed', sa.BigInteger()),
            sa.Column('created_at', sa.DateTime()),
        )
        op.create_index('ix_question_variant_answers_student_id', 'question_variant_answers', ['student_id'])
        op.create_index('ix_question_variant_answers_answer_id', 'question_variant_answers', ['answer_id'])


def downgrade():
    for t in ('question_variant_answers', 'question_templates'):
        if _has_table(t):
            op.drop_table(t)
