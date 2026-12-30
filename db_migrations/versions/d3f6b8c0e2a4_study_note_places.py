"""student study area: study_note_places (where a student stopped reading a note)

One row per student and topic note: the tab and the paragraph that was at the
top of the screen, so the note opens there next time (website and app).
Guarded/idempotent.

Revision ID: d3f6b8c0e2a4
Revises: c2e5a7b9d1f3
Create Date: 2026-12-30 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'd3f6b8c0e2a4'
down_revision = 'c2e5a7b9d1f3'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('study_note_places'):
        op.create_table(
            'study_note_places',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
            sa.Column('subject_id', sa.Integer(), nullable=False),
            sa.Column('topic', sa.String(150), nullable=False),
            sa.Column('tab', sa.String(10)),
            sa.Column('block', sa.Integer()),
            sa.Column('frac', sa.Float()),
            sa.Column('pct', sa.Integer()),
            sa.Column('label', sa.String(150)),
            sa.Column('updated_at', sa.DateTime()),
            sa.UniqueConstraint('student_id', 'subject_id', 'topic', name='unique_study_note_place'),
        )
        op.create_index('ix_study_note_places_student_at', 'study_note_places', ['student_id', 'updated_at'])


def downgrade():
    if _has_table('study_note_places'):
        op.drop_table('study_note_places')
