"""mock_jamb_questions.image_required: staff (or a failed picture download)
said the question needs a picture, whatever its wording. Guarded/idempotent.

Revision ID: e3a5c7d9f1b2
Revises: d2f4a6b8c0e1
Create Date: 2026-11-30 02:30:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'e3a5c7d9f1b2'
down_revision = 'd2f4a6b8c0e1'
branch_labels = None
depends_on = None


def _has_col(table, col):
    try:
        return col in {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return False


def upgrade():
    if not _has_col('mock_jamb_questions', 'image_required'):
        op.add_column('mock_jamb_questions', sa.Column('image_required', sa.Boolean(), server_default=sa.false()))


def downgrade():
    if _has_col('mock_jamb_questions', 'image_required'):
        op.drop_column('mock_jamb_questions', 'image_required')
