"""University-aspiration reference data.

Powers the student "university choice" fields: which University a student wants to
attend, the Course (with its department) and the competitive JAMB cut-off that
becomes the student's target. Course carries the nationally-standard JAMB/WAEC
subject requirements + a base competitive cut-off; a University can carry a small
"bump" (competitive schools run higher), and a UniversityCourse row can pin an
explicit cut-off for a specific university+course pair (admin-editable).
"""
from models.models import db, local_now


class University(db.Model):
    __tablename__ = 'universities'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False, unique=True)
    abbreviation = db.Column(db.String(20))
    state = db.Column(db.String(60))
    ownership = db.Column(db.String(20))          # Federal / State / Private
    # Added to a course's base cut-off for this school (competitive federals run
    # higher). Effective target = course.base_cutoff + this (unless overridden).
    cutoff_bump = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=local_now)

    def as_dict(self):
        return {'id': self.id, 'name': self.name, 'abbreviation': self.abbreviation or '',
                'state': self.state or '', 'ownership': self.ownership or '',
                'cutoff_bump': self.cutoff_bump or 0, 'is_active': bool(self.is_active),
                'label': f'{self.name}' + (f' ({self.abbreviation})' if self.abbreviation else '')}

    def __repr__(self):
        return f'<University {self.abbreviation or self.name}>'


class Course(db.Model):
    __tablename__ = 'courses'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False, unique=True)
    department = db.Column(db.String(120))
    # Representative competitive JAMB score for this course nationally (a score
    # that would put a candidate in strong contention for admission).
    base_cutoff = db.Column(db.Integer, default=180)
    # Nationally-standard requirements (comma-separated subject names). JAMB is
    # English (compulsory) + three others; WAEC is the credit subjects needed.
    jamb_subjects = db.Column(db.Text)
    waec_subjects = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=local_now)

    @staticmethod
    def _parse_groups(raw):
        """Parse a requirement string into alternative-groups. Slots are separated
        by commas; within a slot, ``|`` lists interchangeable subjects, any one of
        which satisfies it — e.g. ``Commerce|Financial Accounting`` means either
        Commerce OR Financial Accounting counts (as most universities allow)."""
        groups = []
        for item in (raw or '').split(','):
            alts = [a.strip() for a in item.split('|') if a.strip()]
            if alts:
                groups.append(alts)
        return groups

    @property
    def jamb_requirement_groups(self):
        """JAMB requirements as alternative-groups (list of lists)."""
        return self._parse_groups(self.jamb_subjects)

    @property
    def waec_requirement_groups(self):
        """O'level requirements as alternative-groups (list of lists)."""
        return self._parse_groups(self.waec_subjects)

    @property
    def jamb_subject_list(self):
        """Canonical JAMB combo — the primary (first) option of each slot. Identical
        to the raw list when no ``|`` alternatives are used."""
        return [g[0] for g in self.jamb_requirement_groups]

    @property
    def waec_subject_list(self):
        """Canonical O'level combo — the primary option of each slot."""
        return [g[0] for g in self.waec_requirement_groups]

    def as_dict(self):
        return {'id': self.id, 'name': self.name, 'department': self.department or '',
                'base_cutoff': self.base_cutoff or 180,
                'jamb_subjects': self.jamb_subject_list, 'waec_subjects': self.waec_subject_list,
                'is_active': bool(self.is_active), 'label': self.name}

    def __repr__(self):
        return f'<Course {self.name}>'


class UniversityCourse(db.Model):
    """Optional explicit cut-off override for a specific university+course pair."""
    __tablename__ = 'university_courses'

    id = db.Column(db.Integer, primary_key=True)
    university_id = db.Column(db.Integer, db.ForeignKey('universities.id'), nullable=False, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False, index=True)
    jamb_cutoff = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=local_now)

    __table_args__ = (db.UniqueConstraint('university_id', 'course_id', name='uq_university_course'),)

    university = db.relationship('University')
    course = db.relationship('Course')

    def __repr__(self):
        return f'<UniversityCourse u{self.university_id} c{self.course_id} {self.jamb_cutoff}>'


class StudentScholarship(db.Model):
    """A scholarship / financial-aid record a student is pursuing or holds."""
    __tablename__ = 'student_scholarships'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    name = db.Column(db.String(160), nullable=False)
    provider = db.Column(db.String(160))
    amount = db.Column(db.Float)
    status = db.Column(db.String(20))            # Prospective / Applied / Awarded / Declined
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=local_now)

    def as_dict(self):
        return {'id': self.id, 'name': self.name, 'provider': self.provider or '',
                'amount': self.amount, 'status': self.status or '', 'notes': self.notes or ''}

    def __repr__(self):
        return f'<StudentScholarship {self.name} s{self.student_id}>'


def effective_cutoff(university, course):
    """The competitive JAMB target for a university+course: an explicit
    UniversityCourse override if present, else the course base + the university's
    bump, capped at 400. Course base alone when no university is chosen yet."""
    if course is None:
        return None
    base = course.base_cutoff or 180
    if university is None:
        return min(base, 400)
    row = UniversityCourse.query.filter_by(
        university_id=university.id, course_id=course.id, is_active=True).first()
    if row and row.jamb_cutoff:
        return min(int(row.jamb_cutoff), 400)
    return min(base + (university.cutoff_bump or 0), 400)


class AdmissionFormula(db.Model):
    """How one institution turns JAMB, PUTME and O'level into its admission
    aggregate, set by the admin from the institution's notice, written the way
    institutions publish it:
        JAMB × jamb_mult + PUTME × putme_mult + (O'level points + bonus) × olevel_mult
    O'level points: ``olevel_count`` subjects (``olevel_rule`` 'course': English,
    Maths and the course's subjects; 'jamb': the four UTME subjects), plus
    ``sitting_bonus`` when all came from one sitting. The *_weight columns are
    each part's share of the whole (kept for formulas saved before multipliers)."""
    __tablename__ = 'admission_formulas'

    id = db.Column(db.Integer, primary_key=True)
    university_id = db.Column(db.Integer, db.ForeignKey('universities.id'), nullable=False, unique=True)
    jamb_weight = db.Column(db.Float, default=50)
    putme_weight = db.Column(db.Float, default=50)
    putme_max = db.Column(db.Integer, default=100)
    olevel_weight = db.Column(db.Float, default=0)
    olevel_points = db.Column(db.Text)              # JSON {"A1": 4, ...}
    olevel_count = db.Column(db.Integer, default=5)
    sitting_bonus = db.Column(db.Float, default=0)   # added to the O'level points total (one sitting)
    jamb_mult = db.Column(db.Float)                  # None: a formula saved before multipliers
    putme_mult = db.Column(db.Float)
    olevel_mult = db.Column(db.Float)
    olevel_rule = db.Column(db.String(10), default='course')
    min_jamb = db.Column(db.Integer, default=150)
    session = db.Column(db.String(20))               # e.g. 2025/2026, the notice it came from
    note = db.Column(db.Text)
    confirmed = db.Column(db.Boolean, default=False)  # the admin checked it against the notice
    updated_at = db.Column(db.DateTime, default=local_now, onupdate=local_now)

    university = db.relationship('University')


class AdmissionCutoff(db.Model):
    """The aggregate (on the institution's own scale) a course needed at an institution, from its
    last admission list. Without one, an estimate from the JAMB cut-off is used."""
    __tablename__ = 'admission_cutoffs'

    id = db.Column(db.Integer, primary_key=True)
    university_id = db.Column(db.Integer, db.ForeignKey('universities.id'), nullable=False, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    aggregate = db.Column(db.Float, nullable=False)
    session = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=local_now)

    __table_args__ = (db.UniqueConstraint('university_id', 'course_id', name='uq_admission_cutoff'),)

    course = db.relationship('Course')
