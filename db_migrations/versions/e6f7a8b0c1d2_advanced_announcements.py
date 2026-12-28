"""advanced announcements: pictures, files, classes, posting time, replies

announcements gains picture_ids, file_ids, targets, jamb_only, post_at,
notified_at and reply_kind. announcement_seen records that a student opened a
notice; announcement_replies holds Yes/No and "I'll attend" answers.
Guarded/idempotent (also added on first use).

Revision ID: e6f7a8b0c1d2
Revises: d5e6f7a8b0c1
Create Date: 2026-12-28 10:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'e6f7a8b0c1d2'
down_revision = 'd5e6f7a8b0c1'
branch_labels = None
depends_on = None

_COLS = [('picture_ids', sa.Text()), ('file_ids', sa.Text()), ('targets', sa.Text()),
         ('jamb_only', sa.Boolean()), ('post_at', sa.DateTime()), ('notified_at', sa.DateTime()),
         ('reply_kind', sa.String(12))]


def _insp():
    return sa.inspect(op.get_bind())


def upgrade():
    insp = _insp()
    tables = insp.get_table_names()
    if 'announcements' in tables:
        have = {c['name'] for c in insp.get_columns('announcements')}
        for name, typ in _COLS:
            if name not in have:
                op.add_column('announcements', sa.Column(name, typ))
    if 'announcement_seen' not in tables:
        op.create_table(
            'announcement_seen',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('announcement_id', sa.Integer(), sa.ForeignKey('announcements.id', ondelete='CASCADE'), nullable=False),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE'), nullable=False),
            sa.Column('seen_at', sa.DateTime()),
            sa.UniqueConstraint('announcement_id', 'student_id', name='uq_ann_seen'),
        )
        op.create_index('ix_announcement_seen_announcement_id', 'announcement_seen', ['announcement_id'])
        op.create_index('ix_announcement_seen_student_id', 'announcement_seen', ['student_id'])
    if 'announcement_replies' not in tables:
        op.create_table(
            'announcement_replies',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('announcement_id', sa.Integer(), sa.ForeignKey('announcements.id', ondelete='CASCADE'), nullable=False),
            sa.Column('who', sa.String(8), nullable=False),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE')),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE')),
            sa.Column('answer', sa.String(12), nullable=False),
            sa.Column('answered_at', sa.DateTime()),
        )
        op.create_index('ix_announcement_replies_announcement_id', 'announcement_replies', ['announcement_id'])
        op.create_index('ix_announcement_replies_student_id', 'announcement_replies', ['student_id'])
        op.create_index('ix_announcement_replies_user_id', 'announcement_replies', ['user_id'])


def downgrade():
    for t in ('announcement_replies', 'announcement_seen'):
        if t in _insp().get_table_names():
            op.drop_table(t)
    have = {c['name'] for c in _insp().get_columns('announcements')}
    for name, _ in reversed(_COLS):
        if name in have:
            op.drop_column('announcements', name)
