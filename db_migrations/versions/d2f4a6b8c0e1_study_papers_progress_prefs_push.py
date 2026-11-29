"""study area round 4: students' own practice papers (kept apart from school
mocks), weekly progress points, study preferences (reminders) and student
phone subscriptions for reminders. Guarded/idempotent.

Revision ID: d2f4a6b8c0e1
Revises: c9e1f3a5b7d9
Create Date: 2026-11-29 21:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'd2f4a6b8c0e1'
down_revision = 'c9e1f3a5b7d9'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('study_papers'):
        op.create_table(
            'study_papers',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('subject_ids', sa.String(60)),
            sa.Column('paper', sa.Text()),
            sa.Column('answers', sa.Text()),
            sa.Column('duration_minutes', sa.Integer()),
            sa.Column('status', sa.String(15)),
            sa.Column('started_at', sa.DateTime()),
            sa.Column('submitted_at', sa.DateTime()),
            sa.Column('total_score', sa.Integer()),
            sa.Column('scores', sa.Text()),
        )
        op.create_index('ix_study_papers_student_id', 'study_papers', ['student_id'])
    if not _has_table('study_progress'):
        op.create_table(
            'study_progress',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('week', sa.Date(), nullable=False),
            sa.Column('projected', sa.Integer()),
            sa.Column('out_of', sa.Integer()),
            sa.Column('answered', sa.Integer()),
            sa.Column('accuracy', sa.Integer()),
            sa.Column('updated_at', sa.DateTime()),
            sa.UniqueConstraint('student_id', 'week', name='unique_study_progress'),
        )
        op.create_index('ix_study_progress_student_id', 'study_progress', ['student_id'])
    if not _has_table('study_prefs'):
        op.create_table(
            'study_prefs',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False, unique=True),
            sa.Column('remind', sa.Boolean()),
            sa.Column('remind_at', sa.String(5)),
            sa.Column('last_reminded_on', sa.Date()),
            sa.Column('updated_at', sa.DateTime()),
        )
    if not _has_table('student_push_subscriptions'):
        op.create_table(
            'student_push_subscriptions',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('endpoint', sa.String(500), nullable=False, unique=True),
            sa.Column('p256dh', sa.String(255), nullable=False),
            sa.Column('auth', sa.String(255), nullable=False),
            sa.Column('created_at', sa.DateTime()),
        )
        op.create_index('ix_student_push_subscriptions_student_id', 'student_push_subscriptions', ['student_id'])


def downgrade():
    for t in ('student_push_subscriptions', 'study_prefs', 'study_progress', 'study_papers'):
        if _has_table(t):
            op.drop_table(t)
