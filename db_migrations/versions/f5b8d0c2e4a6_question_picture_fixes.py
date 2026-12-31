"""study area: question_picture_fixes (a student's "Fix the picture")

The question's picture before, the cleaned-up and/or redrawn versions and the
one the student picked, so staff can see and undo it. Guarded/idempotent.

Revision ID: f5b8d0c2e4a6
Revises: e4a7c9b1d3f5
Create Date: 2026-12-31 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'f5b8d0c2e4a6'
down_revision = 'e4a7c9b1d3f5'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('question_picture_fixes'):
        op.create_table(
            'question_picture_fixes',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('student_id', sa.Integer()),
            sa.Column('status', sa.String(10), nullable=False, server_default='proposed'),
            sa.Column('before_url', sa.String(300), nullable=False),
            sa.Column('clean_url', sa.String(300)),
            sa.Column('redraw_url', sa.String(300)),
            sa.Column('chosen', sa.String(10)),
            sa.Column('chosen_url', sa.String(300)),
            sa.Column('note', sa.String(300)),
            sa.Column('created_at', sa.DateTime()),
            sa.Column('applied_at', sa.DateTime()),
            sa.Column('undone_at', sa.DateTime()),
            sa.Column('undone_by', sa.Integer()),
        )
        for col in ('question_id', 'student_id', 'status', 'created_at'):
            op.create_index('ix_question_picture_fixes_' + col, 'question_picture_fixes', [col])


def downgrade():
    if _has_table('question_picture_fixes'):
        op.drop_table('question_picture_fixes')
