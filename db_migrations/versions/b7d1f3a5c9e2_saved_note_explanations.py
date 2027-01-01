"""study area: saved_note_explanations ("Explain this" answers kept in a student's notes)

Each row points at a shared note_explanations row; shown under the line the
student asked about. Guarded/idempotent.

Revision ID: b7d1f3a5c9e2
Revises: a6c9e1d3f5b8
Create Date: 2027-01-01 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'b7d1f3a5c9e2'
down_revision = 'a6c9e1d3f5b8'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('saved_note_explanations'):
        op.create_table(
            'saved_note_explanations',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
            sa.Column('subject_id', sa.Integer(), nullable=False),
            sa.Column('topic', sa.String(200), nullable=False),
            sa.Column('explanation_id', sa.Integer(), sa.ForeignKey('note_explanations.id', ondelete='CASCADE'), nullable=False),
            sa.Column('created_at', sa.DateTime()),
            sa.UniqueConstraint('student_id', 'explanation_id', name='unique_saved_note_explanation'),
        )
        op.create_index('ix_saved_note_explanations_topic', 'saved_note_explanations', ['student_id', 'subject_id', 'topic'])


def downgrade():
    if _has_table('saved_note_explanations'):
        op.drop_table('saved_note_explanations')
