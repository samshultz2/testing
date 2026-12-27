"""student tracking: student_activity_log and student_devices

student_activity_log: what a student did on the portal or app and for how
long. student_devices: the browsers and phones a student signs in from (a
random cookie id or a hash of the app's notification id).
Guarded/idempotent (both are also created on first use).

Revision ID: d5e6f7a8b0c1
Revises: c4d5e6f7a8b0
Create Date: 2026-12-27 20:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'd5e6f7a8b0c1'
down_revision = 'c4d5e6f7a8b0'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('student_activity_log'):
        op.create_table(
            'student_activity_log',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
            sa.Column('started_at', sa.DateTime(), nullable=False),
            sa.Column('ended_at', sa.DateTime()),
            sa.Column('area', sa.String(10)),
            sa.Column('activity', sa.String(160)),
            sa.Column('source', sa.String(6)),
        )
        op.create_index('ix_student_activity_log_student_id', 'student_activity_log', ['student_id'])
        op.create_index('ix_student_activity_log_started_at', 'student_activity_log', ['started_at'])
    if not _has_table('student_devices'):
        op.create_table(
            'student_devices',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
            sa.Column('device_key', sa.String(64), nullable=False),
            sa.Column('source', sa.String(6)),
            sa.Column('label', sa.String(100)),
            sa.Column('first_seen', sa.DateTime()),
            sa.Column('last_seen', sa.DateTime()),
            sa.Column('logins', sa.Integer()),
        )
        op.create_index('ix_student_devices_student_id', 'student_devices', ['student_id'])
        op.create_index('ix_student_devices_device_key', 'student_devices', ['device_key'])


def downgrade():
    for t in ('student_devices', 'student_activity_log'):
        if _has_table(t):
            op.drop_table(t)
