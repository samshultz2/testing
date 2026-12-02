"""mock_jamb_offline_packages: papers exported for an offline Mock JAMB
sitting (Exam Kit), so uploaded results are marked against the paper each
student was given. Guarded/idempotent.

Revision ID: a2c4e6f8b0d1
Revises: f1b3d5e7a9c2
Create Date: 2026-12-03 09:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'a2c4e6f8b0d1'
down_revision = 'f1b3d5e7a9c2'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('mock_jamb_offline_packages'):
        op.create_table(
            'mock_jamb_offline_packages',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('mock_exam_id', sa.Integer(), sa.ForeignKey('mock_jamb_exams.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('nonce', sa.String(32), nullable=False, unique=True),
            sa.Column('papers', sa.Text()),
            sa.Column('students', sa.Integer()),
            sa.Column('created_by', sa.Integer()),
            sa.Column('created_at', sa.DateTime()),
            sa.Column('uploaded', sa.Integer()),
            sa.Column('last_upload_at', sa.DateTime()),
        )
        op.create_index('ix_mock_jamb_offline_packages_mock_exam_id', 'mock_jamb_offline_packages',
                        ['mock_exam_id'])


def downgrade():
    if _has_table('mock_jamb_offline_packages'):
        op.drop_table('mock_jamb_offline_packages')
