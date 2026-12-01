"""study: confidence + time per answer, flashcards, weekly study plans.
Guarded/idempotent.

Revision ID: b6d8f0a2c4e5
Revises: a5c7e9b1d3f4
Create Date: 2026-12-01 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'b6d8f0a2c4e5'
down_revision = 'a5c7e9b1d3f4'
branch_labels = None
depends_on = None


def _insp():
    return sa.inspect(op.get_bind())


def _has_table(name):
    try:
        return name in _insp().get_table_names()
    except Exception:
        return False


def _cols(table):
    try:
        return {c['name'] for c in _insp().get_columns(table)}
    except Exception:
        return set()


def upgrade():
    if _has_table('study_answers'):
        have = _cols('study_answers')
        with op.batch_alter_table('study_answers') as b:
            if 'confident' not in have:
                b.add_column(sa.Column('confident', sa.Boolean(), nullable=True))
            if 'seconds' not in have:
                b.add_column(sa.Column('seconds', sa.SmallInteger(), nullable=True))
    if not _has_table('study_cards'):
        op.create_table(
            'study_cards',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('subject_id', sa.Integer()),
            sa.Column('kind', sa.String(6), nullable=False),
            sa.Column('source', sa.String(10)),
            sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE')),
            sa.Column('fact_key', sa.String(40)),
            sa.Column('topic', sa.String(150)),
            sa.Column('front', sa.Text()),
            sa.Column('back', sa.Text()),
            sa.Column('box', sa.Integer()),
            sa.Column('due', sa.Date()),
            sa.Column('reps', sa.Integer()),
            sa.Column('lapses', sa.Integer()),
            sa.Column('last_at', sa.DateTime()),
            sa.Column('created_at', sa.DateTime()),
            sa.UniqueConstraint('student_id', 'question_id', name='unique_study_card_q'),
            sa.UniqueConstraint('student_id', 'fact_key', name='unique_study_card_fact'),
        )
        op.create_index('ix_study_cards_student_id', 'study_cards', ['student_id'])
        op.create_index('ix_study_cards_subject_id', 'study_cards', ['subject_id'])
        op.create_index('ix_study_cards_due', 'study_cards', ['due'])
    if not _has_table('study_plans'):
        op.create_table(
            'study_plans',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('week', sa.Date(), nullable=False),
            sa.Column('items', sa.Text()),
            sa.Column('created_at', sa.DateTime()),
            sa.UniqueConstraint('student_id', 'week', name='unique_study_plan'),
        )
        op.create_index('ix_study_plans_student_id', 'study_plans', ['student_id'])


def downgrade():
    for t in ('study_plans', 'study_cards'):
        if _has_table(t):
            op.drop_table(t)
    if _has_table('study_answers'):
        have = _cols('study_answers')
        with op.batch_alter_table('study_answers') as b:
            for c in ('seconds', 'confident'):
                if c in have:
                    b.drop_column(c)
