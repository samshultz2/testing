"""Learn in steps: which step of a topic a past question tests

Adds the topic_step_tags table. Guarded/idempotent.

Revision ID: 8d4f0b2e6c3a
Revises: 7c3e9a1d5b2f
Create Date: 2026-12-24 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = '8d4f0b2e6c3a'
down_revision = '7c3e9a1d5b2f'
branch_labels = None
depends_on = None


def _has(table):
    try:
        return sa.inspect(op.get_bind()).has_table(table)
    except Exception:
        return False


def upgrade():
    if _has('topic_step_tags'):
        return
    op.create_table(
        'topic_step_tags',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('subject_id', sa.Integer(), nullable=False, index=True),
        sa.Column('topic', sa.String(150), nullable=False),
        sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                  nullable=False, index=True),
        sa.Column('step_key', sa.String(80), nullable=False, server_default=''),
        sa.Column('source', sa.String(8)),
        sa.Column('created_at', sa.DateTime()),
        sa.UniqueConstraint('subject_id', 'topic', 'question_id', name='unique_topic_step_tag'),
    )


def downgrade():
    if _has('topic_step_tags'):
        op.drop_table('topic_step_tags')
