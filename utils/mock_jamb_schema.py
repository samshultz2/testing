"""Lazy, idempotent schema self-heal for the Mock JAMB tables.

Production runs with SKIP_CREATE_ALL=1 (Alembic owns the schema), so the runtime
``ADD COLUMN`` ensure in models is skipped there. When a tenant database has not
yet had the latest Alembic migrations applied, pages that load a
``MockJAMBExam`` (e.g. the blueprint editor) would 500 on a missing column.

This module adds the post-baseline Mock JAMB columns to whatever database is
currently bound, once per engine, guarded so it never errors. It is safe to call
at the top of every Mock JAMB request — the check is cached per engine URL.
"""
from __future__ import annotations

_ensured = set()   # engine URLs already checked this process


def _cols(inspector, table):
    try:
        return {c['name'] for c in inspector.get_columns(table)}
    except Exception:
        return None


def ensure_mock_jamb_schema():
    """Add any missing Mock JAMB columns to the current tenant DB (idempotent,
    best-effort). Cached per engine so the cost is a no-op after the first call."""
    from models import db
    try:
        engine = db.engine
    except Exception:
        return
    key = str(getattr(engine, 'url', 'default'))
    if key in _ensured:
        return

    from sqlalchemy import inspect, text
    stmts = []
    try:
        insp = inspect(engine)
    except Exception:
        _ensured.add(key)
        return

    ex = _cols(insp, 'mock_jamb_exams')
    if ex is not None:
        add = {
            'is_published': 'BOOLEAN DEFAULT 0',
            'duration_minutes': 'INTEGER DEFAULT 120',
            'questions_per_subject': 'INTEGER',
            'blueprint': 'TEXT',
            'novel_title': 'VARCHAR(150)',
            'source_mode': "VARCHAR(10) DEFAULT 'bank'",
            'eligible_levels': 'VARCHAR(200)',
            'extra_bodies': 'VARCHAR(40)',
            'review_mode': "VARCHAR(10) DEFAULT 'submit'",
        }
        for col, ddl in add.items():
            if col not in ex:
                stmts.append(f'ALTER TABLE mock_jamb_exams ADD COLUMN {col} {ddl}')

    mq = _cols(insp, 'mock_jamb_questions')
    if mq is not None:
        add = {
            'section': 'VARCHAR(40)', 'exam_body': "VARCHAR(10) DEFAULT 'JAMB'",
            'difficulty': 'VARCHAR(10)', 'source': 'VARCHAR(20)',
            'source_ref': 'VARCHAR(40)', 'exam_year': 'VARCHAR(8)',
            'needs_image': 'BOOLEAN DEFAULT 0',
            'image_not_needed': 'BOOLEAN DEFAULT 0',
            'syllabus_item_code': 'VARCHAR(60)',
            'syllabus_secondary_codes': 'VARCHAR(200)',
            'question_type': "VARCHAR(10) DEFAULT 'objective'",
            'answer_text': 'TEXT',
            'explanation': 'TEXT',
            'image_required': 'BOOLEAN DEFAULT 0',
            'option_e': 'VARCHAR(400)',
            'explanation_source': 'VARCHAR(10)',
            'answer_source': 'VARCHAR(10)',
            'ai_answer_check': 'VARCHAR(8)',
            'ai_answer': 'VARCHAR(1)',
            'ai_checked_at': 'TIMESTAMP',
        }
        for col, ddl in add.items():
            if col not in mq:
                stmts.append(f'ALTER TABLE mock_jamb_questions ADD COLUMN {col} {ddl}')

    sa_cols = _cols(insp, 'study_answers')
    if sa_cols is not None:
        for col, ddl in {'confident': 'BOOLEAN', 'seconds': 'SMALLINT'}.items():
            if col not in sa_cols:
                stmts.append(f'ALTER TABLE study_answers ADD COLUMN {col} {ddl}')
    if mq is not None:
        for col, ddl in {'repeat_group': 'INTEGER', 'repeat_count': 'SMALLINT'}.items():
            if col not in mq:
                stmts.append(f'ALTER TABLE mock_jamb_questions ADD COLUMN {col} {ddl}')

    qr = _cols(insp, 'question_reports')
    if qr is not None and 'seen_at' not in qr:
        stmts.append('ALTER TABLE question_reports ADD COLUMN seen_at TIMESTAMP')

    nc = _cols(insp, 'jamb_novel_chapters')
    if nc and 'summary' not in nc:
        stmts.append('ALTER TABLE jamb_novel_chapters ADD COLUMN summary TEXT')

    mp = _cols(insp, 'mock_jamb_passages')
    if mp is not None and 'section' not in mp:
        stmts.append('ALTER TABLE mock_jamb_passages ADD COLUMN section VARCHAR(40)')

    sp = _cols(insp, 'study_prefs')
    if sp is not None and 'nudges' not in sp:
        stmts.append('ALTER TABLE study_prefs ADD COLUMN nudges BOOLEAN DEFAULT TRUE')

    sr_ = _cols(insp, 'study_rounds')
    if sr_ is not None and 'question_ids' not in sr_:
        stmts.append('ALTER TABLE study_rounds ADD COLUMN question_ids TEXT')

    if stmts:
        try:
            with engine.begin() as conn:
                for s in stmts:
                    try:
                        conn.execute(text(s))
                    except Exception:
                        pass   # column may already exist / concurrent add
        except Exception:
            pass

    # Create the imported-syllabus tables if this tenant DB predates them.
    try:
        from models.mock_jamb import MockJAMBSyllabus, MockJAMBSyllabusNode, StudyAnswer, StudyBookmark, StudyDaily
        from models.mock_jamb import StudyNote, QuestionReport, StudyAssignment, StudyAssignmentResult
        from models.mock_jamb import StudyPaper, StudyProgress, StudyPrefs, StudentPushSubscription, TopicNote
        from models.mock_jamb import StudyCard, StudyPlan, JambNovel, JambNovelChapter, MockJAMBOfflinePackage, NovelMark
        from models.mock_jamb import TopicStepTag, StudyPaperTime, SubjectSheet, StudyBadge, StudyBuddy, StudyWeekGoal, StudyRound
        from models.models_cbt import StudentPresence
        db.metadata.create_all(
            bind=engine,
            tables=[MockJAMBSyllabus.__table__, MockJAMBSyllabusNode.__table__,
                    StudyAnswer.__table__, StudyBookmark.__table__, StudyDaily.__table__,
                    StudyNote.__table__, QuestionReport.__table__, StudyAssignment.__table__,
                    StudyAssignmentResult.__table__, StudyPaper.__table__, StudyProgress.__table__,
                    StudyPrefs.__table__, StudentPushSubscription.__table__, TopicNote.__table__,
                    StudyCard.__table__, StudyPlan.__table__, StudentPresence.__table__,
                    JambNovel.__table__, JambNovelChapter.__table__, MockJAMBOfflinePackage.__table__,
                    NovelMark.__table__, TopicStepTag.__table__, StudyPaperTime.__table__,
                    SubjectSheet.__table__, StudyBadge.__table__, StudyBuddy.__table__, StudyWeekGoal.__table__, StudyRound.__table__],
            checkfirst=True,
        )
    except Exception:
        pass

    _ensured.add(key)
