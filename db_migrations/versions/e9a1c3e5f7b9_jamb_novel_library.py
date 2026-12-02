"""jamb_novels + jamb_novel_chapters: a novel's PDF copy, chapters to read
online and which questions students get on it (real JAMB / school practice /
both). Guarded/idempotent.

Revision ID: e9a1c3e5f7b9
Revises: d8f0b2c4e6a7
Create Date: 2026-12-02 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'e9a1c3e5f7b9'
down_revision = 'd8f0b2c4e6a7'
branch_labels = None
depends_on = None


def _has_table(name):
    try:
        return name in sa.inspect(op.get_bind()).get_table_names()
    except Exception:
        return False


def upgrade():
    if not _has_table('jamb_novels'):
        op.create_table(
            'jamb_novels',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('key', sa.String(120), nullable=False, unique=True),
            sa.Column('title', sa.String(150), nullable=False),
            sa.Column('question_source', sa.String(10), server_default='both'),
            sa.Column('pdf_name', sa.String(200)),
            sa.Column('pdf_original', sa.String(200)),
            sa.Column('pdf_size', sa.Integer()),
            sa.Column('pdf_downloadable', sa.Boolean(), server_default=sa.true()),
            sa.Column('updated_at', sa.DateTime()),
            sa.Column('updated_by', sa.Integer()),
        )
    if not _has_table('jamb_novel_chapters'):
        op.create_table(
            'jamb_novel_chapters',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('novel_id', sa.Integer(), sa.ForeignKey('jamb_novels.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('number', sa.Integer(), nullable=False),
            sa.Column('title', sa.String(200)),
            sa.Column('body', sa.Text(), nullable=False),
            sa.Column('words', sa.Integer()),
            sa.Column('published', sa.Boolean(), server_default=sa.true()),
            sa.Column('updated_at', sa.DateTime()),
        )
        op.create_index('ix_jamb_novel_chapters_novel_id', 'jamb_novel_chapters', ['novel_id'])


def downgrade():
    if _has_table('jamb_novel_chapters'):
        op.drop_table('jamb_novel_chapters')
    if _has_table('jamb_novels'):
        op.drop_table('jamb_novels')
