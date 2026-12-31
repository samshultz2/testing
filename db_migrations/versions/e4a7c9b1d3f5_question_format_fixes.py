"""study area: question_format_fixes (a student's "Fix the formatting")

The AI's tidied version of a question and the question as it was, so staff can
see every fix and undo it. Guarded/idempotent.

Revision ID: e4a7c9b1d3f5
Revises: d3f6b8c0e2a4
Create Date: 2026-12-31 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'e4a7c9b1d3f5'
down_revision = 'd3f6b8c0e2a4'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('question_format_fixes'):
        op.create_table(
            'question_format_fixes',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('student_id', sa.Integer()),
            sa.Column('status', sa.String(10), nullable=False, server_default='proposed'),
            sa.Column('before', sa.Text(), nullable=False),
            sa.Column('after', sa.Text()),
            sa.Column('note', sa.String(200)),
            sa.Column('created_at', sa.DateTime()),
            sa.Column('applied_at', sa.DateTime()),
            sa.Column('undone_at', sa.DateTime()),
            sa.Column('undone_by', sa.Integer()),
        )
        op.create_index('ix_question_format_fixes_question_id', 'question_format_fixes', ['question_id'])
        op.create_index('ix_question_format_fixes_student_id', 'question_format_fixes', ['student_id'])
        op.create_index('ix_question_format_fixes_status', 'question_format_fixes', ['status'])
        op.create_index('ix_question_format_fixes_created_at', 'question_format_fixes', ['created_at'])


def downgrade():
    if _has_table('question_format_fixes'):
        op.drop_table('question_format_fixes')
