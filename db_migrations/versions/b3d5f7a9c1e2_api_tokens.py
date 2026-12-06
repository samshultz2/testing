"""api_tokens: sign-in tokens for the mobile app (hashed). Guarded/idempotent.

Revision ID: b3d5f7a9c1e2
Revises: a2c4e6f8b0d1
Create Date: 2026-12-06 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'b3d5f7a9c1e2'
down_revision = 'a2c4e6f8b0d1'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('api_tokens'):
        op.create_table(
            'api_tokens',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('kind', sa.String(20), nullable=False, server_default='student'),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id', ondelete='CASCADE')),
            sa.Column('token_hash', sa.String(64), nullable=False, unique=True),
            sa.Column('pw_mark', sa.String(16)),
            sa.Column('device', sa.String(120)),
            sa.Column('platform', sa.String(20)),
            sa.Column('app_version', sa.String(20)),
            sa.Column('created_at', sa.DateTime()),
            sa.Column('last_used_at', sa.DateTime()),
            sa.Column('revoked_at', sa.DateTime()),
        )
        op.create_index('ix_api_tokens_student_id', 'api_tokens', ['student_id'])


def downgrade():
    if _has_table('api_tokens'):
        op.drop_table('api_tokens')
