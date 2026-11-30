"""topic_notes: lesson notes per subject topic, written from past questions
(by AI, checked and published by a teacher). Guarded/idempotent.

Revision ID: a5c7e9b1d3f4
Revises: f4b6d8e0a2c3
Create Date: 2026-11-30 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'a5c7e9b1d3f4'
down_revision = 'f4b6d8e0a2c3'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('topic_notes'):
        op.create_table(
            'topic_notes',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('subject_id', sa.Integer(), sa.ForeignKey('subjects.id'), nullable=False),
            sa.Column('topic', sa.String(150), nullable=False),
            sa.Column('body', sa.Text()),
            sa.Column('status', sa.String(10)),
            sa.Column('source', sa.String(10)),
            sa.Column('question_count', sa.Integer()),
            sa.Column('error', sa.String(300)),
            sa.Column('created_at', sa.DateTime()),
            sa.Column('updated_at', sa.DateTime()),
            sa.Column('updated_by', sa.Integer()),
            sa.UniqueConstraint('subject_id', 'topic', name='unique_topic_note'),
        )
        op.create_index('ix_topic_notes_subject_id', 'topic_notes', ['subject_id'])


def downgrade():
    if _has_table('topic_notes'):
        op.drop_table('topic_notes')
