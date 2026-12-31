"""study area: note_explanations ("Explain this" on a line of the notes)

The highlighted text and the AI's explanation, kept so each line is explained
once. Guarded/idempotent.

Revision ID: a6c9e1d3f5b8
Revises: f5b8d0c2e4a6
Create Date: 2026-12-31 15:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'a6c9e1d3f5b8'
down_revision = 'f5b8d0c2e4a6'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('note_explanations'):
        op.create_table(
            'note_explanations',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('subject_id', sa.Integer()),
            sa.Column('topic', sa.String(200)),
            sa.Column('key', sa.String(40), nullable=False, unique=True),
            sa.Column('text', sa.Text(), nullable=False),
            sa.Column('body', sa.Text(), nullable=False),
            sa.Column('student_id', sa.Integer()),
            sa.Column('uses', sa.Integer(), server_default='1'),
            sa.Column('created_at', sa.DateTime()),
        )
        for col in ('subject_id', 'student_id', 'created_at'):
            op.create_index('ix_note_explanations_' + col, 'note_explanations', [col])


def downgrade():
    if _has_table('note_explanations'):
        op.drop_table('note_explanations')
