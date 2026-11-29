"""study area round 3: teacher-set study work, question reports, notes, explanations

Adds study_assignments, study_assignment_results, question_reports,
study_notes and mock_jamb_questions.explanation / explanation_source.
Guarded/idempotent.

Revision ID: c9e1f3a5b7d9
Revises: b8d0e2f4a6c8
Create Date: 2026-11-29 20:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = 'c9e1f3a5b7d9'
down_revision = 'b8d0e2f4a6c8'
branch_labels = None
depends_on = None


def _insp():
    return sa.inspect(op.get_bind())


def _has_table(name):
    try:
        return name in _insp().get_table_names()
    except Exception:
        return False


def _has_col(table, col):
    try:
        return col in {c['name'] for c in _insp().get_columns(table)}
    except Exception:
        return False


def upgrade():
    if _has_table('mock_jamb_questions'):
        if not _has_col('mock_jamb_questions', 'explanation'):
            op.add_column('mock_jamb_questions', sa.Column('explanation', sa.Text()))
        if not _has_col('mock_jamb_questions', 'explanation_source'):
            op.add_column('mock_jamb_questions', sa.Column('explanation_source', sa.String(10)))

    if not _has_table('study_notes'):
        op.create_table(
            'study_notes',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('text', sa.Text(), nullable=False),
            sa.Column('updated_at', sa.DateTime()),
            sa.UniqueConstraint('student_id', 'question_id', name='unique_study_note'),
        )
        op.create_index('ix_study_notes_student_id', 'study_notes', ['student_id'])

    if not _has_table('question_reports'):
        op.create_table(
            'question_reports',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('question_id', sa.Integer(), sa.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id')),
            sa.Column('reason', sa.String(20), nullable=False),
            sa.Column('note', sa.String(500)),
            sa.Column('status', sa.String(10)),
            sa.Column('created_at', sa.DateTime()),
            sa.Column('resolved_at', sa.DateTime()),
            sa.Column('resolved_by', sa.Integer()),
        )
        op.create_index('ix_question_reports_question_id', 'question_reports', ['question_id'])
        op.create_index('ix_question_reports_student_id', 'question_reports', ['student_id'])
        op.create_index('ix_question_reports_status', 'question_reports', ['status'])

    if not _has_table('study_assignments'):
        op.create_table(
            'study_assignments',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('title', sa.String(120), nullable=False),
            sa.Column('subject_id', sa.Integer(), sa.ForeignKey('subjects.id'), nullable=False),
            sa.Column('class_id', sa.Integer(), sa.ForeignKey('school_classes.id'), nullable=False),
            sa.Column('arm_id', sa.Integer(), sa.ForeignKey('class_arms.id')),
            sa.Column('topic', sa.String(120)),
            sa.Column('exam_year', sa.String(8)),
            sa.Column('exam_body', sa.String(10)),
            sa.Column('question_ids', sa.Text()),
            sa.Column('total', sa.Integer()),
            sa.Column('due_date', sa.Date()),
            sa.Column('note', sa.String(300)),
            sa.Column('created_by', sa.Integer()),
            sa.Column('created_at', sa.DateTime()),
        )
        op.create_index('ix_study_assignments_class_id', 'study_assignments', ['class_id'])

    if not _has_table('study_assignment_results'):
        op.create_table(
            'study_assignment_results',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('assignment_id', sa.Integer(), sa.ForeignKey('study_assignments.id', ondelete='CASCADE'),
                      nullable=False),
            sa.Column('student_id', sa.Integer(), sa.ForeignKey('students.id'), nullable=False),
            sa.Column('correct', sa.Integer()),
            sa.Column('total', sa.Integer()),
            sa.Column('attempts', sa.Integer()),
            sa.Column('completed_at', sa.DateTime()),
            sa.UniqueConstraint('assignment_id', 'student_id', name='unique_study_assignment_result'),
        )
        op.create_index('ix_study_assignment_results_assignment_id', 'study_assignment_results', ['assignment_id'])
        op.create_index('ix_study_assignment_results_student_id', 'study_assignment_results', ['student_id'])


def downgrade():
    for t in ('study_assignment_results', 'study_assignments', 'question_reports', 'study_notes'):
        if _has_table(t):
            op.drop_table(t)
    for c in ('explanation_source', 'explanation'):
        if _has_col('mock_jamb_questions', c):
            op.drop_column('mock_jamb_questions', c)
