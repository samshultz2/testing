"""student study area: study_card_reviews (one row per flashcard answer)

Lets the student activity page say how a flashcard session went ("knew 12
of 20"). Guarded/idempotent.

Revision ID: c2e5a7b9d1f3
Revises: b1d4f6a8c3e7
Create Date: 2026-12-29 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'c2e5a7b9d1f3'
down_revision = 'b1d4f6a8c3e7'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('study_card_reviews'):
        op.create_table(
            'study_card_reviews',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
            sa.Column('card_id', sa.Integer()),
            sa.Column('subject_id', sa.Integer()),
            sa.Column('topic', sa.String(150)),
            sa.Column('knew', sa.Boolean()),
            sa.Column('created_at', sa.DateTime()),
        )
        op.create_index('ix_study_card_reviews_student_at', 'study_card_reviews', ['student_id', 'created_at'])


def downgrade():
    if _has_table('study_card_reviews'):
        op.drop_table('study_card_reviews')
