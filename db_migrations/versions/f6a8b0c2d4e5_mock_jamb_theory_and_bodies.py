"""mock jamb: theory questions + per-mock extra exam bodies

``mock_jamb_questions.question_type`` ('objective' | 'theory') and
``answer_text`` (a theory question's model answer) let WAEC/NECO theory
questions live in the bank. ``mock_jamb_exams.extra_bodies`` names the other
exams (e.g. 'WAEC') whose objective questions a mock may also draw; empty means
JAMB-style questions only. Guarded/idempotent.

Revision ID: f6a8b0c2d4e5
Revises: e5f7a9b1c3d4
Create Date: 2026-11-29 10:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'f6a8b0c2d4e5'
down_revision = 'e5f7a9b1c3d4'
branch_labels = None
depends_on = None


def _has_column(table, column):
    try:
        return column in {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return False


def upgrade():
    with op.batch_alter_table('mock_jamb_questions', schema=None) as b:
        if not _has_column('mock_jamb_questions', 'question_type'):
            b.add_column(sa.Column('question_type', sa.String(10), nullable=True,
                                   server_default='objective'))
        if not _has_column('mock_jamb_questions', 'answer_text'):
            b.add_column(sa.Column('answer_text', sa.Text(), nullable=True))
    if not _has_column('mock_jamb_exams', 'extra_bodies'):
        with op.batch_alter_table('mock_jamb_exams', schema=None) as b:
            b.add_column(sa.Column('extra_bodies', sa.String(40), nullable=True))


def downgrade():
    with op.batch_alter_table('mock_jamb_questions', schema=None) as b:
        if _has_column('mock_jamb_questions', 'answer_text'):
            b.drop_column('answer_text')
        if _has_column('mock_jamb_questions', 'question_type'):
            b.drop_column('question_type')
    if _has_column('mock_jamb_exams', 'extra_bodies'):
        with op.batch_alter_table('mock_jamb_exams', schema=None) as b:
            b.drop_column('extra_bodies')
