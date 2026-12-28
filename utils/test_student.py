"""The school's test student.

An admin makes one student account to try the student app and the student
pages exactly as a student would. It must never show up in the school's own
data: class lists, attendance, scores, broadsheets, report cards, CBT and
mock results, leaderboards, counts, analytics, messages to parents …

Rather than remembering it in hundreds of queries, one rule at the database
layer hides it: every ORM read of ``Student``, and of any table whose
``student_id`` points at a student, leaves the test student out. The one
exception is a request made *by* the test student (its app token or its
student-portal sign-in), which sees its own rows so everything works for it.

Code that must see it (its own sign-in, the admin page that manages it)
passes ``.execution_options(include_test_students=True)``.
"""
from sqlalchemy import event, or_, select
from sqlalchemy.orm import Session, with_loader_criteria

OPT = 'include_test_students'
_KEY = '_test_student_ids'
_refs = None


def everywhere(stmt):
    """``stmt`` (a query or select) with the test student left in."""
    return stmt.execution_options(**{OPT: True})


def test_ids(sess=None):
    """Ids of the test student(s), cached for the database session."""
    from models import db, Student
    sess = sess or db.session()
    ids = sess.info.get(_KEY)
    if ids is None:
        try:
            ids = frozenset(r[0] for r in sess.execute(
                select(Student.id).where(Student.is_test.is_(True)).execution_options(**{OPT: True})))
        except Exception:
            ids = frozenset()
        sess.info[_KEY] = ids
    return ids


def forget(sess=None):
    """Drop the cached ids (after the test student is made or removed)."""
    from models import db
    (sess or db.session()).info.pop(_KEY, None)


def allow(student_id):
    """This request is the test student's own: let it see itself."""
    from flask import g, has_request_context
    if has_request_context() and student_id:
        g.test_student_ok = int(student_id)


def _allowed():
    from flask import g, has_request_context, session
    if not has_request_context():
        return None
    a = g.get('test_student_ok')
    if a:
        return a
    try:
        return session.get('cbt_student_id')        # signed in on the student portal
    except Exception:
        return None


# Rows the test student makes that the staff should still see: a report on a
# wrong question is about the question, not the student (staff pages group
# reports by question and never name who sent them).
SHOWN_TABLES = {'question_reports'}


def _ref_classes():
    """Mapped classes with a ``student_id`` column pointing at students.id."""
    global _refs
    if _refs is None:
        from models import db
        out = {}
        for m in db.Model.registry.mappers:
            col = m.local_table.c.get('student_id') if hasattr(m.local_table, 'c') else None
            if col is None or not hasattr(m.class_, 'student_id'):
                continue
            if m.local_table.name in SHOWN_TABLES:
                continue
            if any(fk.column.table.name == 'students' for fk in col.foreign_keys):
                out[m] = m.class_
        _refs = out
    return _refs


def _hide(state):
    if not state.is_select or state.execution_options.get(OPT):
        return
    from models import Student
    mappers = set(state.all_mappers)
    if not mappers:
        return
    refs = _ref_classes()
    smap = Student.__mapper__
    touched = [refs[m] for m in mappers if m in refs]
    if smap not in mappers and not touched:
        return
    ids = test_ids(state.session)
    if not ids:
        return
    hidden = tuple(sorted(ids - {_allowed()}))
    if not hidden:
        return
    opts = []
    if smap in mappers:
        opts.append(with_loader_criteria(Student, lambda c: c.id.notin_(hidden), include_aliases=True))
    for cls in touched:
        opts.append(with_loader_criteria(cls, lambda c: or_(c.student_id.is_(None), c.student_id.notin_(hidden)),
                                         include_aliases=True))
    state.statement = state.statement.options(*opts)


def init():
    if not event.contains(Session, 'do_orm_execute', _hide):
        event.listen(Session, 'do_orm_execute', _hide)


# ---- managing it (the admin page and the staff app) --------------------------
CLASS_SETTING = 'test_student_class'          # "class_id:arm_id", kept across terms


class TestStudentError(ValueError):
    pass


def current():
    """The school's test student (active), or None."""
    from models import Student
    return everywhere(Student.query.filter(Student.is_test.is_(True), Student.is_active.is_(True))
                      .order_by(Student.id.desc())).first()


def class_options():
    """[(key 'class_id:arm_id', label)] for this term's classes."""
    from models import ClassArmAssignment, SchoolClass
    from utils.helpers import get_active_term
    term = get_active_term()
    if not term:
        return []
    rows = (ClassArmAssignment.query.join(SchoolClass, SchoolClass.id == ClassArmAssignment.class_id)
            .filter(ClassArmAssignment.term_id == term.id)
            .order_by(SchoolClass.level, SchoolClass.name, ClassArmAssignment.arm_id).all())
    out, seen = [], set()
    for a in rows:
        key = '%d:%d' % (a.class_id, a.arm_id)
        if key not in seen:
            seen.add(key)
            out.append((key, a.display_name))
    return out


def chosen_class():
    from models import SchoolSettings
    try:
        return SchoolSettings.get(CLASS_SETTING, '') or ''
    except Exception:
        return ''


def ensure_enrolled(st, commit=True):
    """Keep the test student in its chosen class for the active term (a new term
    has new classes, and promotion never sees it)."""
    from models import db, StudentEnrollment, ClassArmAssignment
    from utils.helpers import get_active_term
    if st is None or not getattr(st, 'is_test', False):
        return
    key, term = chosen_class(), get_active_term()
    try:
        cid, aid = [int(x) for x in key.split(':')]
    except ValueError:
        return
    if not term:
        return
    asg = ClassArmAssignment.query.filter_by(term_id=term.id, class_id=cid, arm_id=aid).first()
    if asg is None:
        return
    mine = everywhere(StudentEnrollment.query.join(ClassArmAssignment,
                      StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                      .filter(StudentEnrollment.student_id == st.id, ClassArmAssignment.term_id == term.id)).all()
    if any(e.class_arm_assignment_id == asg.id and e.is_active for e in mine):
        return
    for e in mine:
        e.is_active = e.class_arm_assignment_id == asg.id
    if not any(e.class_arm_assignment_id == asg.id for e in mine):
        db.session.add(StudentEnrollment(student_id=st.id, class_arm_assignment_id=asg.id, is_active=True))
    if asg.branch_id and st.branch_id != asg.branch_id:
        st.branch_id = asg.branch_id
    if commit:
        db.session.commit()


def jamb_options():
    """The JAMB subjects a student can be given (the student form's list)."""
    from utils.exam_subject_config import get_config, offered, current_exam_year
    from utils.helpers import WAEC_SUBJECTS
    y = current_exam_year()
    got = offered('jamb', y) if y else None
    return list(got or get_config()['jamb']['catalog'] or WAEC_SUBJECTS)


JAMB_MAX = 4

# 1st and 2nd choice, as on a real student's record.
CHOICE_FIELDS = ('target_university_id', 'target_course_id', 'target2_university_id', 'target2_course_id')


def choice_options():
    """Active universities and courses to choose from (the student form's lists)."""
    try:
        from models import University, Course
        return {'universities': [{'id': u.id, 'name': u.as_dict()['label']} for u in
                                 University.query.filter_by(is_active=True).order_by(University.name)],
                'courses': [{'id': c.id, 'name': c.name} for c in
                            Course.query.filter_by(is_active=True).order_by(Course.name)]}
    except Exception:
        return {'universities': [], 'courses': []}


def _check_choices(raw):
    from models import db, University, Course
    out = {}
    for k in CHOICE_FIELDS:
        v = str((raw or {}).get(k) or '').strip()
        if not v:
            out[k] = None
            continue
        model = University if 'university' in k else Course
        row = db.session.get(model, int(v)) if v.isdigit() else None
        if row is None or not row.is_active:
            raise TestStudentError('Choose the university and course from the lists.')
        out[k] = row.id
    return out


def _cutoff(st):
    if not st.target_course_id:
        return None
    try:
        from models import db, University, Course, effective_cutoff
        return effective_cutoff(db.session.get(University, st.target_university_id) if st.target_university_id else None,
                                db.session.get(Course, st.target_course_id))
    except Exception:
        return st.jamb_target


def save(first_name, surname, gender, login_id, password='', class_key='', middle_name='', jamb_subjects=None, choices=None):
    """Make or update the test student. Returns it."""
    from models import db, Student, SchoolSettings
    first_name, surname = (first_name or '').strip()[:50], (surname or '').strip()[:50]
    middle_name, login_id = (middle_name or '').strip()[:50], (login_id or '').strip()[:20]
    gender = gender if gender in ('Male', 'Female') else ''
    if not first_name or not surname:
        raise TestStudentError('Enter a first name and a surname.')
    if not gender:
        raise TestStudentError('Choose a gender.')
    if not login_id:
        raise TestStudentError('Enter the Student ID it signs in with.')
    choices = _check_choices(choices) if choices is not None else None
    if jamb_subjects is not None:
        allowed = set(jamb_options())
        jamb_subjects = [x for x in dict.fromkeys(j.strip() for j in jamb_subjects if j and j.strip())]
        if allowed and any(x not in allowed for x in jamb_subjects):
            raise TestStudentError('Choose JAMB subjects from the list.')
        if len(jamb_subjects) > JAMB_MAX:
            raise TestStudentError('Choose at most %d JAMB subjects.' % JAMB_MAX)
    if class_key and class_key not in dict(class_options()):
        raise TestStudentError('Choose one of this term\'s classes.')
    st = current()
    taken = everywhere(Student.query.filter(Student.student_id == login_id)).first()
    if taken is not None and (st is None or taken.id != st.id):
        raise TestStudentError('That Student ID is already used — choose another.')
    if st is None and len(password or '') < 4:
        raise TestStudentError('Choose a password of at least 4 characters.')
    if password and len(password) < 4:
        raise TestStudentError('The password must be at least 4 characters.')
    if st is None:
        st = Student(is_test=True, is_active=True, is_graduated=False)
        db.session.add(st)
    st.first_name, st.middle_name, st.surname, st.gender, st.student_id = first_name, middle_name or None, surname, gender, login_id
    if password:
        st.set_portal_password(password)
    if jamb_subjects is not None:
        st.jamb_subjects = ', '.join(jamb_subjects) or None
    if choices is not None:
        first = (st.target_university_id, st.target_course_id)
        for k, v in choices.items():
            setattr(st, k, v)
        if (st.target_university_id, st.target_course_id) != first:
            st.jamb_target = _cutoff(st)          # as a real student's form fills it in
    if class_key:
        SchoolSettings.set(CLASS_SETTING, class_key, 'string', "The test student's class")
    db.session.commit()
    forget()
    ensure_enrolled(st)
    return st


def _retire(st):
    """Take the test student out of use for good: it can't sign in, its
    Student ID is freed, and it (with everything it did) stays hidden."""
    import uuid
    from models import db, ApiToken
    from utils import timeutil
    st.is_active = False
    st.student_id = ('X%d%s' % (st.id, uuid.uuid4().hex))[:20]
    everywhere(ApiToken.query.filter(ApiToken.student_id == st.id, ApiToken.revoked_at.is_(None))).update(
        {ApiToken.revoked_at: timeutil.now(), ApiToken.push_token: None}, synchronize_session=False)


def start_fresh():
    """A brand-new test student with the same details and password: no answers,
    streaks, badges or papers. (The old one is retired, never deleted, so
    nothing that points at it can break.)"""
    from models import db, Student
    old = current()
    if old is None:
        raise TestStudentError('There is no test student yet.')
    keep = dict(first_name=old.first_name, middle_name=old.middle_name, surname=old.surname, gender=old.gender,
                student_id=old.student_id, portal_password_hash=old.portal_password_hash, branch_id=old.branch_id,
                jamb_subjects=old.jamb_subjects, jamb_target=old.jamb_target,
                **{k: getattr(old, k) for k in CHOICE_FIELDS})
    _retire(old)
    db.session.flush()
    new = Student(is_test=True, is_active=True, is_graduated=False, **keep)
    db.session.add(new)
    db.session.commit()
    forget()
    ensure_enrolled(new)
    return new


def remove():
    from models import db
    st = current()
    if st is None:
        return
    _retire(st)
    db.session.commit()
    forget()


def summary(st=None):
    """What the admin page shows (never the password)."""
    st = st if st is not None else current()
    opts = dict(class_options())
    key = chosen_class()
    return {'exists': st is not None,
            'first_name': st.first_name if st else '', 'middle_name': (st.middle_name or '') if st else '',
            'surname': st.surname if st else '', 'gender': st.gender if st else '',
            'login_id': st.student_id if st else '', 'class_key': key if key in opts else '',
            'jamb_subjects': list(st.jamb_subject_list or []) if st else [],
            'jamb_options': jamb_options(), 'jamb_max': JAMB_MAX,
            'choices': {k: (getattr(st, k) or '') if st else '' for k in CHOICE_FIELDS},
            'jamb_target': (st.jamb_target if st else None),
            **choice_options(),
            'class_name': opts.get(key, ''), 'classes': [{'key': k, 'name': n} for k, n in opts.items()],
            'topics': [{'key': t['key'], 'subject': t['subject'], 'topic': t['topic'], 'answers': t['answers'],
                        'questions': t['questions'], 'last': t['last'].strftime('%d %b %Y') if t['last'] else ''}
                       for t in (studied_topics(st) if st is not None else [])]}



# ---- clearing chosen topics from the test student's study history ---------------------------
def studied_topics(st=None):
    from utils import study_history
    st = st or current()
    return study_history.topics(st) if st is not None else []


def clear_topics(keys, st=None):
    from utils import study_history
    st = st or current()
    if st is None:
        raise TestStudentError('There is no test student yet.')
    try:
        return study_history.clear(st, keys)
    except study_history.NothingPicked as e:
        raise TestStudentError(str(e))
