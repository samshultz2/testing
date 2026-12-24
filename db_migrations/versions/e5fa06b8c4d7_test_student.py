"""Test student: students.is_test

The school's test student (an admin's account for trying the student app),
hidden from every list and report. Guarded/idempotent.

Revision ID: e5fa06b8c4d7
Revises: d4e9f5a7b3c6
Create Date: 2026-12-24 22:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'e5fa06b8c4d7'
down_revision = 'd4e9f5a7b3c6'
branch_labels = None
depends_on = None


def _cols(table):
    try:
        return {c['name'] for c in sa.inspect(op.get_bind()).get_columns(table)}
    except Exception:
        return None


def upgrade():
    cols = _cols('students')
    if cols is None or 'is_test' in cols:
        return
    op.add_column('students', sa.Column('is_test', sa.Boolean(), nullable=True, server_default=sa.false()))
    op.create_index('ix_students_is_test', 'students', ['is_test'])


def downgrade():
    cols = _cols('students')
    if cols and 'is_test' in cols:
        op.drop_index('ix_students_is_test', table_name='students')
        op.drop_column('students', 'is_test')
