"""What staff see a student doing: every study screen has its own label."""
from models import db, Subject
from utils import student_presence as sp


def test_every_label_names_a_real_screen(app):
    known = set(app.view_functions)
    missing = [k for k in list(sp._LABELS) + list(sp._APP_LABELS) + list(sp._APP_POSTS) if k not in known]
    assert not missing


def test_study_screens_say_what_the_student_is_doing(app):
    with app.app_context():
        s = Subject(name='Mathematics'); db.session.add(s); db.session.commit()
        lab = lambda ep, va=None, a=None: sp._label(ep, a or {}, va or {}, sp._APP_LABELS if ep.startswith('api_v1.') else None)[1]
        assert lab('api_v1.study_subject', {'subject_id': s.id}) == 'App: Studying: Mathematics'
        assert lab('api_v1.study_topic_steps', {'subject_id': s.id}, {'topic': 'Calculus'}) == 'App: Learning in steps: Mathematics · Calculus'
        assert lab('api_v1.study_topic_notes', {'subject_id': s.id}, {'topic': 'Calculus'}) == 'App: Reading notes: Mathematics · Calculus'
        assert lab('api_v1.study_sheet', {'subject_id': s.id}) == 'App: Formula and fact sheet: Mathematics'
        assert lab('api_v1.study_badges') == 'App: Badges'
        assert lab('api_v1.challenges_one', {'cid': 1}) == 'App: A challenge from a friend'
        assert lab('mock_jamb_portal.study_steps', {'subject_id': s.id}, {'topic': 'Calculus'}) == 'Learning in steps: Mathematics · Calculus'
        assert lab('mock_jamb_portal.study_round_review', {'round_id': 1}) == 'Reviewing a recent score'
