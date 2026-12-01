"""student_presence (who's online on the student portal and doing what) and
repeated-question groups on mock_jamb_questions. Guarded/idempotent.

Revision ID: c7e9a1b3d5f6
Revises: b6d8f0a2c4e5
Create Date: 2026-12-01 15:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'c7e9a1b3d5f6'
down_revision = 'b6d8f0a2c4e5'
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
    if not _has_table('student_presence'):
        op.create_table(
            'student_presence',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False, unique=True),
            sa.Column('last_seen', sa.DateTime()),
            sa.Column('since', sa.DateTime()),
            sa.Column('area', sa.String(10)),
            sa.Column('activity', sa.String(160)),
            sa.Column('path', sa.String(250)),
            sa.Column('device', sa.String(80)),
            sa.Column('ip', sa.String(60)),
        )
        op.create_index('ix_student_presence_last_seen', 'student_presence', ['last_seen'])
    if _has_table('mock_jamb_questions'):
        have = _cols('mock_jamb_questions')
        with op.batch_alter_table('mock_jamb_questions') as b:
            if 'repeat_group' not in have:
                b.add_column(sa.Column('repeat_group', sa.Integer(), nullable=True))
            if 'repeat_count' not in have:
                b.add_column(sa.Column('repeat_count', sa.SmallInteger(), nullable=True))
        try:
            op.create_index('ix_mock_jamb_questions_repeat_group', 'mock_jamb_questions', ['repeat_group'])
        except Exception:
            pass


def downgrade():
    if _has_table('student_presence'):
        op.drop_table('student_presence')
    if _has_table('mock_jamb_questions'):
        have = _cols('mock_jamb_questions')
        with op.batch_alter_table('mock_jamb_questions') as b:
            for c in ('repeat_count', 'repeat_group'):
                if c in have:
                    b.drop_column(c)
