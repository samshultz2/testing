"""Production runs with SKIP_CREATE_ALL=1: a table exists there only if an
Alembic migration or ensure_tables() creates it. Every model table must be
created by one of them, or requests touching it fail with "relation does not
exist" (as admission_formulas and novel_reading once did)."""
import os
import tempfile

from sqlalchemy import create_engine, inspect


def test_every_model_table_reaches_a_production_database(app):
    from models import db
    from utils.finance_ledger import ensure_tables, _migration_tables
    with app.app_context():
        eng = create_engine('sqlite:///' + os.path.join(tempfile.mkdtemp(), 'prod.db'))
        ensure_tables(bind=eng)
        made = set(inspect(eng).get_table_names()) | _migration_tables()
        missing = sorted(set(db.metadata.tables) - made)
        assert not missing, missing
        assert {'admission_formulas', 'admission_cutoffs', 'novel_reading', 'novel_marks',
                'novel_word_meanings'} <= set(inspect(eng).get_table_names())
        ensure_tables(bind=eng)            # a second run changes nothing and doesn't fail
