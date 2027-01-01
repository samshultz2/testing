"""
Mock JAMB Examination Models
Extends the existing JAMB model to support multiple mock examinations per session
"""
from datetime import datetime
from models.models import db


class MockJAMBExam(db.Model):
    """
    Represents a single Mock JAMB examination event.
    Schools typically conduct 3-4 mock exams before the real JAMB.
    """
    __tablename__ = 'mock_jamb_exams'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    exam_number = db.Column(db.Integer, nullable=False)
    session_id = db.Column(db.Integer, db.ForeignKey('academic_sessions.id'), nullable=False)
    exam_date = db.Column(db.Date, nullable=False)
    branch_id = db.Column(db.Integer, db.ForeignKey('branches.id'))   # owning branch (for scoping)
    is_active = db.Column(db.Boolean, default=True)
    is_completed = db.Column(db.Boolean, default=False)
    is_published = db.Column(db.Boolean, default=False)   # students may sit it online
    duration_minutes = db.Column(db.Integer, default=120)  # the in-app sitting timer
    questions_per_subject = db.Column(db.Integer)  # legacy cap (NULL = use blueprint / all)
    blueprint = db.Column(db.Text)   # optional JSON {subject_key: {section: count}} per-mock override
    novel_title = db.Column(db.String(150))  # JAMB-approved novel for this mock's English paper
    source_mode = db.Column(db.String(10), default='bank')  # 'bank' (draw from bank) | 'manual'
    # Exams besides JAMB whose OBJECTIVE bank questions this mock may also draw,
    # e.g. 'WAEC' or 'WAEC,NECO'. Empty (the default): JAMB-style questions only.
    extra_bodies = db.Column(db.String(40))
    # Comma-separated SchoolClass names allowed to sit online. Empty/NULL = the
    # graduating SSS3 class only (the JAMB cohort) — the default.
    eligible_levels = db.Column(db.String(200))
    # When students may see the correct answers after submitting:
    # 'submit' straight away (default), 'closed' once the sitting is closed, 'off' never.
    review_mode = db.Column(db.String(10), default='submit', server_default='submit')
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    session = db.relationship('AcademicSession', backref=db.backref('mock_jamb_exams', lazy='dynamic'))
    branch = db.relationship('Branch')
    results = db.relationship('MockJAMBResult', backref='exam', lazy='dynamic', cascade='all, delete-orphan')
    
    __table_args__ = (
        # Exam numbers are unique per session *within a branch*, so each branch
        # can run its own First/Second/... mock for the same session.
        db.UniqueConstraint('session_id', 'exam_number', 'branch_id', name='unique_mock_exam_per_session'),
    )
    
    @property
    def display_name(self):
        ordinals = {1: 'First', 2: 'Second', 3: 'Third', 4: 'Fourth'}
        ordinal = ordinals.get(self.exam_number, f'{self.exam_number}th')
        return f"{ordinal} Mock JAMB"
    
    REVIEW_MODES = (('submit', 'Straight after they submit'),
                    ('closed', 'Only after I close the sitting'),
                    ('off', 'Never'))

    def answers_visible(self):
        """May a student who has submitted see the correct answers now?"""
        mode = (self.review_mode or 'submit')
        if mode == 'off':
            return False
        if mode == 'closed':
            return not self.is_published
        return True

    @property
    def student_count(self):
        return self.results.count()
    
    @property
    def average_score(self):
        results = self.results.all()
        if not results:
            return 0
        return sum(r.total_score for r in results) / len(results)


class MockJAMBResult(db.Model):
    """Individual student results for a mock JAMB examination."""
    __tablename__ = 'mock_jamb_results'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    mock_exam_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_exams.id'), nullable=False)
    total_score = db.Column(db.Integer, nullable=False)
    subject1 = db.Column(db.String(50))
    subject1_score = db.Column(db.Integer)
    subject2 = db.Column(db.String(50))
    subject2_score = db.Column(db.Integer)
    subject3 = db.Column(db.String(50))
    subject3_score = db.Column(db.Integer)
    subject4 = db.Column(db.String(50))
    subject4_score = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    student = db.relationship('Student', backref=db.backref(
        'mock_jamb_results', lazy='dynamic', cascade='all, delete-orphan'))
    
    __table_args__ = (
        db.UniqueConstraint('student_id', 'mock_exam_id', name='unique_student_mock_result'),
    )
    
    @property
    def subjects_list(self):
        subjects = []
        if self.subject1:
            subjects.append({'name': self.subject1, 'score': self.subject1_score or 0})
        if self.subject2:
            subjects.append({'name': self.subject2, 'score': self.subject2_score or 0})
        if self.subject3:
            subjects.append({'name': self.subject3, 'score': self.subject3_score or 0})
        if self.subject4:
            subjects.append({'name': self.subject4, 'score': self.subject4_score or 0})
        return subjects
    
    @property
    def performance_level(self):
        if self.total_score >= 300:
            return 'Excellent'
        elif self.total_score >= 250:
            return 'Very Good'
        elif self.total_score >= 200:
            return 'Good'
        elif self.total_score >= 180:
            return 'Fair'
        else:
            return 'Needs Improvement'
    
    @property
    def performance_color(self):
        colors = {
            'Excellent': 'success',
            'Very Good': 'info',
            'Good': 'primary',
            'Fair': 'warning',
            'Needs Improvement': 'danger'
        }
        return colors.get(self.performance_level, 'secondary')


class MockJAMBAnalytics:
    """Analytics and insights for Mock JAMB examinations."""
    
    @staticmethod
    def get_student_progress(student_id, session_id=None):
        query = MockJAMBResult.query.filter_by(student_id=student_id).join(MockJAMBExam)
        if session_id:
            query = query.filter(MockJAMBExam.session_id == session_id)
        results = query.order_by(MockJAMBExam.exam_number).all()
        return MockJAMBAnalytics._progress_from_results(student_id, results)

    @staticmethod
    def _progress_from_results(student_id, results):
        """Build the progress dict from already-loaded, exam-ordered results (each
        with its ``.exam`` available). Lets a cohort be computed from one batched
        query instead of one query per student."""
        if not results:
            return None

        progress_data = []
        prev_score = None
        
        for result in results:
            change = None
            if prev_score is not None:
                change = result.total_score - prev_score
            progress_data.append({
                'exam': result.exam.display_name,
                'exam_number': result.exam.exam_number,
                'exam_date': result.exam.exam_date,
                'score': result.total_score,
                'change': change,
                'subjects': result.subjects_list,
                'performance_level': result.performance_level
            })
            prev_score = result.total_score
        
        if len(progress_data) >= 2:
            first_score = progress_data[0]['score']
            last_score = progress_data[-1]['score']
            total_change = last_score - first_score
            trend = 'improving' if total_change > 0 else 'declining' if total_change < 0 else 'stable'
        else:
            total_change = 0
            trend = 'insufficient_data'
        
        return {
            'student_id': student_id,
            'progress': progress_data,
            'total_change': total_change,
            'trend': trend,
            'exam_count': len(progress_data),
            'average_score': sum(p['score'] for p in progress_data) / len(progress_data),
            'best_score': max(p['score'] for p in progress_data),
            'latest_score': progress_data[-1]['score'] if progress_data else 0
        }
    
    @staticmethod
    def get_exam_statistics(mock_exam_id):
        exam = db.session.get(MockJAMBExam, mock_exam_id)
        if not exam:
            return None
        
        results = exam.results.all()
        if not results:
            return {'exam': exam, 'student_count': 0, 'statistics': None}
        
        scores = [r.total_score for r in results]
        distribution = {
            '300-400': sum(1 for s in scores if s >= 300),
            '250-299': sum(1 for s in scores if 250 <= s < 300),
            '200-249': sum(1 for s in scores if 200 <= s < 250),
            '180-199': sum(1 for s in scores if 180 <= s < 200),
            '0-179': sum(1 for s in scores if s < 180)
        }
        
        subject_scores = {}
        for result in results:
            for subj in result.subjects_list:
                if subj['name'] not in subject_scores:
                    subject_scores[subj['name']] = []
                subject_scores[subj['name']].append(subj['score'])
        
        subject_analysis = []
        for subject, scores_list in subject_scores.items():
            subject_analysis.append({
                'subject': subject,
                'count': len(scores_list),
                'average': sum(scores_list) / len(scores_list),
                'max': max(scores_list),
                'min': min(scores_list),
                'above_50': sum(1 for s in scores_list if s >= 50),
                'above_70': sum(1 for s in scores_list if s >= 70)
            })
        
        return {
            'exam': exam,
            'student_count': len(results),
            'statistics': {
                'average': sum(scores) / len(scores),
                'max': max(scores),
                'min': min(scores),
                'median': sorted(scores)[len(scores) // 2],
                'above_200': sum(1 for s in scores if s >= 200),
                'above_250': sum(1 for s in scores if s >= 250),
                'above_300': sum(1 for s in scores if s >= 300)
            },
            'distribution': distribution,
            'subject_analysis': sorted(subject_analysis, key=lambda x: x['average'], reverse=True),
            'top_performers': sorted(results, key=lambda r: r.total_score, reverse=True)[:10]
        }
    
    @staticmethod
    def compare_mock_exams(session_id):
        exams = MockJAMBExam.query.filter_by(session_id=session_id).order_by(MockJAMBExam.exam_number).all()
        comparison = []
        for exam in exams:
            results = exam.results.all()
            if results:
                scores = [r.total_score for r in results]
                comparison.append({
                    'exam': exam,
                    'exam_number': exam.exam_number,
                    'student_count': len(results),
                    'average': sum(scores) / len(scores),
                    'max': max(scores),
                    'min': min(scores),
                    'above_200': sum(1 for s in scores if s >= 200),
                    'above_250_pct': round(sum(1 for s in scores if s >= 250) / len(scores) * 100, 1)
                })
        return comparison
    
    @staticmethod
    def predict_real_jamb(student_id, session_id):
        return MockJAMBAnalytics._predict_from_progress(
            MockJAMBAnalytics.get_student_progress(student_id, session_id))

    @staticmethod
    def _predict_from_progress(progress):
        """Pure prediction from a progress dict (so a batched caller can reuse the
        exact same maths without re-querying)."""
        if not progress or progress['exam_count'] < 2:
            return None

        # Recent exams are weighted more heavily than earlier ones.
        weights = [(i + 1, p['score']) for i, p in enumerate(progress['progress'])]
        total_weight = sum(w[0] for w in weights)
        predicted_score = sum(w[0] * w[1] for w in weights) / total_weight

        total_change = progress['total_change']
        if progress['trend'] == 'improving':
            predicted_score += min(10, total_change * 0.2)
        elif progress['trend'] == 'declining':
            predicted_score -= min(10, abs(total_change) * 0.1)

        predicted_score = max(0, min(400, round(predicted_score)))

        # Spread of recent scores feeds both the confidence level and the range.
        scores = [p['score'] for p in progress['progress']]
        spread = max(scores) - min(scores)
        margin = max(15, min(40, round(spread / 2) + 10))
        low = max(0, predicted_score - margin)
        high = min(400, predicted_score + margin)

        exam_count = progress['exam_count']
        confidence_level = min(95, 60 + exam_count * 8 - min(20, spread // 5))
        confidence_label = 'high' if exam_count >= 3 and spread < 50 else \
            'medium' if exam_count >= 2 else 'low'

        if progress['trend'] == 'improving':
            recommendation = (
                f"Scores are trending up (+{total_change}). Keep the current "
                f"study routine; a real JAMB score near {high} is within reach."
            )
        elif progress['trend'] == 'declining':
            recommendation = (
                f"Scores have slipped ({total_change}). Review weak subjects "
                f"now to recover before the real exam."
            )
        else:
            recommendation = (
                "Scores are stable. Targeting weaker subjects could push the "
                f"prediction above {predicted_score}."
            )

        return {
            'predicted_score': predicted_score,
            # Keys consumed by templates.
            'predicted_range': {'low': low, 'high': high},
            'improvement_trend': total_change,
            'confidence_level': confidence_level,
            'mock_count': exam_count,
            'recommendation': recommendation,
            # Legacy keys kept for backwards compatibility (API/older callers).
            'confidence': confidence_label,
            'based_on_exams': exam_count,
            'trend': progress['trend'],
            'range': {'low': low, 'high': high},
        }
    
    @staticmethod
    def get_improvement_recommendations(student_id, session_id):
        results = MockJAMBResult.query.filter_by(student_id=student_id).join(MockJAMBExam).filter(
            MockJAMBExam.session_id == session_id
        ).order_by(MockJAMBExam.exam_number.desc()).first()
        
        if not results:
            return None
        
        recommendations = []
        for subj in results.subjects_list:
            score = subj['score']
            subject = subj['name']
            
            if score < 40:
                priority = 'critical'
                rec = f'Focus heavily on {subject}. Consider extra tutoring.'
            elif score < 50:
                priority = 'high'
                rec = f'{subject} needs significant improvement. Review fundamentals.'
            elif score < 60:
                priority = 'medium'
                rec = f'{subject} is fair but can improve. Focus on weak topics.'
            elif score < 75:
                priority = 'low'
                rec = f'{subject} is good. Target challenging questions.'
            else:
                priority = 'none'
                rec = f'Excellent in {subject}. Keep it up!'
            
            recommendations.append({
                'subject': subject,
                'score': score,
                'priority': priority,
                'recommendation': rec
            })
        
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3, 'none': 4}
        recommendations.sort(key=lambda x: priority_order[x['priority']])
        return recommendations


# =============================================================================
# ONLINE MOCK JAMB — question bank (JAMB-standard structures) for the in-app
# sitting. Questions belong to a mock exam + subject; a question that needs a
# shared stimulus (a comprehension passage, cloze text, summary passage, oral
# register instruction) points at a MockJAMBPassage so it can never be served
# without its passage. Diagrams are supported on both passages and questions.
# =============================================================================

class MockJAMBPassage(db.Model):
    """A shared stimulus a group of Mock JAMB questions attach to — a
    comprehension passage, cloze text, summary passage or oral/register lead-in.
    JAMB English (and some others) present several questions against one
    passage."""
    __tablename__ = 'mock_jamb_passages'

    id = db.Column(db.Integer, primary_key=True)
    # NULL mock_exam_id => a reusable *bank* passage (drawn into mocks per the
    # JAMB blueprint). A set id is a legacy per-mock passage (still supported).
    mock_exam_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_exams.id'), nullable=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    section = db.Column(db.String(40))           # JAMB paper section (e.g. comprehension/cloze)
    kind = db.Column(db.String(20), default='comprehension')   # comprehension/cloze/summary/oral/general
    title = db.Column(db.String(150))
    body = db.Column(db.Text)                    # the passage / instruction text
    image_url = db.Column(db.String(300))        # optional figure
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)

    exam = db.relationship('MockJAMBExam', backref=db.backref(
        'passages', lazy='dynamic', cascade='all, delete-orphan'))
    subject = db.relationship('Subject')

    # The sitting draws the pool by (subject_id, mock_exam_id); index it so a burst
    # of students starting an exam does index scans, not full-table scans.
    __table_args__ = (
        db.Index('ix_mock_jamb_passages_subject_pool', 'subject_id', 'mock_exam_id'),
    )

    KINDS = ('comprehension', 'cloze', 'summary', 'oral', 'general')

    @property
    def kind_label(self):
        return {'comprehension': 'Comprehension passage', 'cloze': 'Cloze passage',
                'summary': 'Summary passage', 'oral': 'Oral / register',
                'general': 'Shared instruction'}.get(self.kind, self.kind)


class MockJAMBQuestion(db.Model):
    """One objective Mock JAMB question (4 options, one correct), tagged by
    subject + syllabus topic/sub-topic, optionally attached to a passage and/or
    carrying a diagram image."""
    __tablename__ = 'mock_jamb_questions'

    id = db.Column(db.Integer, primary_key=True)
    # NULL mock_exam_id => a reusable *bank* question drawn into mocks per the
    # JAMB blueprint. A set id is a legacy per-mock question (still supported).
    mock_exam_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_exams.id'), nullable=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    passage_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_passages.id'))   # NULL = stand-alone
    section = db.Column(db.String(40))           # JAMB paper section (drives the blueprint draw)
    exam_body = db.Column(db.String(10), default='JAMB')   # JAMB / WAEC / Both
    difficulty = db.Column(db.String(10))        # optional: easy / medium / hard
    source = db.Column(db.String(20))            # provenance, e.g. 'paste' / 'manual' / 'import'
    source_ref = db.Column(db.String(40))        # external id (dedupe imports)
    exam_year = db.Column(db.String(8))          # the past-question year, when known (e.g. '2018')
    topic = db.Column(db.String(100))
    subtopic = db.Column(db.String(120))
    # Stable syllabus-item code (e.g. 'MATH.NUM.1.A') from an imported syllabus.
    # NULL until a question is tagged; a later retag pass fills it. Names are not
    # used as identifiers — this code is the stable link to a syllabus item.
    syllabus_item_code = db.Column(db.String(60), index=True)
    # Optional comma-separated secondary syllabus item codes (when a question
    # genuinely spans more than one item). Empty/NULL for the common single case.
    syllabus_secondary_codes = db.Column(db.String(200))
    question_text = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(300))        # optional figure / diagram
    # True => the question refers to a figure we couldn't fetch; it is held out
    # of exams until an admin supplies the image (see the "needs images" queue).
    needs_image = db.Column(db.Boolean, default=False)
    # An admin ruled a figure-word match a false alarm: keep it out of the queue.
    image_not_needed = db.Column(db.Boolean, default=False)
    # Staff (or a failed picture download) said this question really needs a
    # picture: it stays in the needs-images queue whatever its wording says.
    image_required = db.Column(db.Boolean, default=False)
    option_a = db.Column(db.String(400))
    option_b = db.Column(db.String(400))
    option_c = db.Column(db.String(400))
    option_d = db.Column(db.String(400))
    option_e = db.Column(db.String(400))         # older WAEC papers had five options (A–E)
    correct_option = db.Column(db.String(1))     # 'A'/'B'/'C'/'D' (or 'E')
    # 'objective' (A–D, the default) or 'theory' (WAEC/NECO written question:
    # no options; ``answer_text`` holds the model answer / marking guide).
    # Theory is never drawn into a JAMB CBT paper.
    question_type = db.Column(db.String(10), default='objective')
    answer_text = db.Column(db.Text)
    answer_source = db.Column(db.String(10))         # theory model answer: None (staff / import) | 'ai'
    # Why the key is right, shown to students after they answer. Written by
    # staff, or generated once by AI on a student's request and then reused.
    explanation = db.Column(db.Text)
    explanation_source = db.Column(db.String(10))    # 'staff' | 'ai'
    # AI answer check (utils/answer_ai): 'agree' | 'differ' | 'unsure', the
    # option it picked, and when. Cleared when someone changes the key.
    ai_answer_check = db.Column(db.String(8))
    ai_answer = db.Column(db.String(1))
    ai_checked_at = db.Column(db.DateTime)
    # Repeated past questions (same question in different years, maybe reworded):
    # questions with the same repeat_group were judged the same; repeat_count is
    # how many papers asked it. Set by utils.question_repeats.
    repeat_group = db.Column(db.Integer, index=True)
    repeat_count = db.Column(db.SmallInteger)
    marks = db.Column(db.Float, default=1)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)

    exam = db.relationship('MockJAMBExam', backref=db.backref(
        'questions', lazy='dynamic', cascade='all, delete-orphan'))
    subject = db.relationship('Subject')
    passage = db.relationship('MockJAMBPassage', backref=db.backref(
        'questions', lazy='dynamic'))

    # The sitting draws the pool by (subject_id, mock_exam_id); index it so a burst
    # of students starting an exam does index scans, not full-table scans of a
    # multi-thousand-row bank.
    __table_args__ = (
        db.Index('ix_mock_jamb_questions_subject_pool', 'subject_id', 'mock_exam_id'),
    )

    @property
    def options(self):
        out = [('A', self.option_a), ('B', self.option_b),
               ('C', self.option_c), ('D', self.option_d)]
        if getattr(self, 'option_e', None):           # five-option (older WAEC) question
            out.append(('E', self.option_e))
        return out


class MockJAMBAttempt(db.Model):
    """A student's online sitting of a mock exam — the in-progress state and the
    graded totals. One per (student, exam); on submit the per-subject scores are
    also written to MockJAMBResult so all the existing analytics keep working."""
    __tablename__ = 'mock_jamb_attempts'

    id = db.Column(db.Integer, primary_key=True)
    mock_exam_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_exams.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.now)
    submitted_at = db.Column(db.DateTime)
    status = db.Column(db.String(15), default='In progress')   # In progress / Submitted
    total_score = db.Column(db.Integer, default=0)             # out of 400
    duration_minutes = db.Column(db.Integer, default=120)      # snapshot of the exam's timer
    # The candidate's drawn paper, cached once at first render as JSON
    # {subject_id: [{"p": passage_id, "q": [qid,...]} | {"q": qid}, ...]}. Reused on
    # every reload/resume and at grading so the expensive pool draw runs ONCE per
    # student instead of on every page load — the key to surviving a mass start.
    paper = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)

    exam = db.relationship('MockJAMBExam', backref=db.backref(
        'attempts', lazy='dynamic', cascade='all, delete-orphan'))
    student = db.relationship('Student', backref=db.backref(
        'mock_jamb_attempts', lazy='dynamic', cascade='all, delete-orphan'))
    answers = db.relationship('MockJAMBAnswer', backref='attempt', lazy='dynamic',
                              cascade='all, delete-orphan')

    __table_args__ = (
        db.UniqueConstraint('mock_exam_id', 'student_id', name='unique_mock_attempt'),
    )


class MockJAMBAnswer(db.Model):
    """One saved answer within an online sitting."""
    __tablename__ = 'mock_jamb_answers'

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_attempts.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id'), nullable=False)
    selected_option = db.Column(db.String(1))
    is_correct = db.Column(db.Boolean, default=False)

    question = db.relationship('MockJAMBQuestion')

    __table_args__ = (
        db.UniqueConstraint('attempt_id', 'question_id', name='unique_mock_answer'),
    )




class StudyAnswer(db.Model):
    """A student's answer while studying past questions in the portal (practice
    or a timed quiz). Every try is kept: the latest per question drives "my
    mistakes", and all of them drive per-topic accuracy."""
    __tablename__ = 'study_answers'
    __table_args__ = (    # one student's answers by subject, by question, by date
        db.Index('ix_study_answers_student_subject_time', 'student_id', 'subject_id', 'created_at'),
        db.Index('ix_study_answers_student_question', 'student_id', 'question_id'),
        db.Index('ix_study_answers_student_time', 'student_id', 'created_at'),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                            nullable=False, index=True)
    subject_id = db.Column(db.Integer, index=True)
    selected = db.Column(db.String(1))           # A–D; empty for a self-marked theory question
    is_correct = db.Column(db.Boolean, default=False)
    mode = db.Column(db.String(10))              # 'practice' | 'quiz' | 'theory'
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)
    confident = db.Column(db.Boolean)            # True "sure", False "guessing", None not said
    seconds = db.Column(db.SmallInteger)         # time spent on the question (practice / quiz)


class StudyDaily(db.Model):
    """A student's Daily mix for one day: the questions chosen (fixed for the
    day, so a reload doesn't reshuffle) and, once finished, the score."""
    __tablename__ = 'study_daily'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    day = db.Column(db.Date, nullable=False)
    question_ids = db.Column(db.Text)            # JSON list, in order
    total = db.Column(db.Integer, default=0)
    correct = db.Column(db.Integer)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (db.UniqueConstraint('student_id', 'day', name='unique_study_daily'),)


class StudyCardReview(db.Model):
    """One flashcard answer (utils/study_coach.grade): knew it or not, so the
    student activity page can say "flashcards: knew 12 of 20 (60%)". The card
    itself keeps only its latest box."""
    __tablename__ = 'study_card_reviews'
    __table_args__ = (db.Index('ix_study_card_reviews_student_at', 'student_id', 'created_at'),)

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    card_id = db.Column(db.Integer)
    subject_id = db.Column(db.Integer)
    topic = db.Column(db.String(150))
    knew = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)


class StudyWeekly(db.Model):
    """A student's weekend review for one week (utils/study_review.py): the
    questions chosen on first open (fixed for the week) and, once finished,
    the score. ``week`` is the Monday."""
    __tablename__ = 'study_weekly'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    week = db.Column(db.Date, nullable=False)
    question_ids = db.Column(db.Text)            # JSON list, in order
    total = db.Column(db.Integer, default=0)
    correct = db.Column(db.Integer)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (db.UniqueConstraint('student_id', 'week', name='unique_study_weekly'),)


class QuestionTemplate(db.Model):
    """A calculation question's number template (utils/question_variants.py):
    the question with slots for its numbers, the formula for the answer and
    how to write the options. Read from the worked solution ('auto') or
    written by a teacher ('staff'); 'off' templates are not used."""
    __tablename__ = 'question_templates'

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                            nullable=False, unique=True)
    subject_id = db.Column(db.Integer, index=True)
    data = db.Column(db.Text)                      # JSON
    status = db.Column(db.String(10), default='ok', index=True)   # ok | off
    source = db.Column(db.String(10), default='auto')             # auto | staff
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now)


class QuestionVariantAnswer(db.Model):
    """An answer given on a number variant (which numbers: the seed), so the
    answer counts as fresh and can be marked again."""
    __tablename__ = 'question_variant_answers'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'), nullable=False)
    answer_id = db.Column(db.Integer, db.ForeignKey('study_answers.id', ondelete='CASCADE'), index=True)
    seed = db.Column(db.BigInteger)
    created_at = db.Column(db.DateTime, default=datetime.now)


class QuestionAIVersion(db.Model):
    """A version of a bank question written by Claude (utils/ai_versions.py):
    new numbers or a new situation, or for a non-calculation question the same
    point asked in new words. Shown only to students who have met the question
    before, and only once a teacher approved it. ``seed`` for marking is -id."""
    __tablename__ = 'question_ai_versions'

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                            nullable=False, index=True)
    subject_id = db.Column(db.Integer, index=True)
    kind = db.Column(db.String(10), default='numbers')            # numbers | reword
    data = db.Column(db.Text)                      # JSON {text, options [[L, t]], correct, explain, checks}
    status = db.Column(db.String(10), default='pending', index=True)   # pending | ok | off | check
    why = db.Column(db.String(300))                # why it was taken out of use
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now)


class QuestionReportVariant(db.Model):
    """The new-numbers version a student was looking at when they reported a
    question: what it said, its options, the answer it marked and what the
    student picked. Kept as text, so it reads the same after the template changes."""
    __tablename__ = 'question_report_variants'

    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('question_reports.id', ondelete='CASCADE'), nullable=False,
                          unique=True)
    question_id = db.Column(db.Integer, index=True)
    seed = db.Column(db.BigInteger)
    shown = db.Column(db.Text)                     # JSON {text, options, correct, selected}
    created_at = db.Column(db.DateTime, default=datetime.now)


class StudyBookmark(db.Model):
    """A past question a student saved to come back to."""
    __tablename__ = 'study_bookmarks'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                            nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (db.UniqueConstraint('student_id', 'question_id', name='unique_study_bookmark'),)


class StudyPaper(db.Model):
    """A full JAMB-style practice paper a student sat on their own, from the
    study page. Kept apart from school mocks on purpose: nothing here is ever
    read by mock broadsheets, analytics, item analysis or predictions (those use
    MockJAMBExam / Attempt / Result / Answer only)."""
    __tablename__ = 'study_papers'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    subject_ids = db.Column(db.String(60))        # comma-separated, in order
    paper = db.Column(db.Text)                    # drawn questions {subject_id: [entries]}
    answers = db.Column(db.Text)                  # {question_id: letter}
    duration_minutes = db.Column(db.Integer, default=120)
    status = db.Column(db.String(15), default='In progress')   # In progress / Submitted
    started_at = db.Column(db.DateTime, default=datetime.now)
    submitted_at = db.Column(db.DateTime)
    total_score = db.Column(db.Integer)           # out of 100 per subject (400 for four)
    scores = db.Column(db.Text)                   # JSON [{subject_id, name, score, correct, total}]


class StudyBuddy(db.Model):
    """Two classmates studying together (utils/study_buddy.py): from_id asked,
    to_id said yes (status 'accepted') or hasn't yet ('pending')."""
    __tablename__ = 'study_buddies'
    __table_args__ = (db.UniqueConstraint('from_id', 'to_id', name='uq_study_buddy'),)

    id = db.Column(db.Integer, primary_key=True)
    from_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    to_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    status = db.Column(db.String(10), nullable=False, default='pending')
    created_at = db.Column(db.DateTime, default=datetime.now)
    accepted_at = db.Column(db.DateTime)


class StudyBadge(db.Model):
    """A badge a student earned while studying (utils/badges.py), kept once
    with the day it was earned; seen = the student has looked at it."""
    __tablename__ = 'study_badges'
    __table_args__ = (db.UniqueConstraint('student_id', 'key', name='uq_study_badge'),)

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    key = db.Column(db.String(40), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.now)
    seen = db.Column(db.Boolean, default=False, nullable=False)


class SubjectSheet(db.Model):
    """A teacher's formula / fact sheet for a subject (replaces the ready-made
    one in utils/fact_sheets.py). status 'hidden' = no sheet for students."""
    __tablename__ = 'subject_sheets'

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False, unique=True)
    body = db.Column(db.Text, nullable=False, default='')
    status = db.Column(db.String(12), nullable=False, default='published')    # published / hidden
    updated_by = db.Column(db.Integer)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)


class StudyPaperTime(db.Model):
    """Seconds a student spent on each question of a practice paper, for the
    "where your time went" report. One row per paper; ``data`` is JSON
    {question_id: seconds}."""
    __tablename__ = 'study_paper_times'

    paper_id = db.Column(db.Integer, db.ForeignKey('study_papers.id', ondelete='CASCADE'), primary_key=True)
    data = db.Column(db.Text, nullable=False, default='{}')


class StudyProgress(db.Model):
    """One point a week on a student's progress chart (projected score and
    accuracy that week)."""
    __tablename__ = 'study_progress'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    week = db.Column(db.Date, nullable=False)     # the Monday
    projected = db.Column(db.Integer)
    out_of = db.Column(db.Integer)
    answered = db.Column(db.Integer)
    accuracy = db.Column(db.Integer)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (db.UniqueConstraint('student_id', 'week', name='unique_study_progress'),)


class StudyPrefs(db.Model):
    """A student's study settings: daily reminder time and whether it's on."""
    __tablename__ = 'study_prefs'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, unique=True)
    remind = db.Column(db.Boolean, default=False)
    remind_at = db.Column(db.String(5), default='18:00')    # HH:MM, school time
    last_reminded_on = db.Column(db.Date)
    nudges = db.Column(db.Boolean, default=True)              # app study reminders and nudges
    note_size = db.Column(db.Integer)                         # notes text size, % (utils/note_places.py SIZES)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)


class StudentPushSubscription(db.Model):
    """A student's phone/browser subscription for study reminders (Web Push)."""
    __tablename__ = 'student_push_subscriptions'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    endpoint = db.Column(db.String(500), nullable=False, unique=True)
    p256dh = db.Column(db.String(255), nullable=False)
    auth = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def as_subscription_info(self):
        return {'endpoint': self.endpoint, 'keys': {'p256dh': self.p256dh, 'auth': self.auth}}


class StudyCard(db.Model):
    """One flashcard in a student's deck, reviewed on a Leitner schedule
    (box 1 → back in 1 day, then 3, 7, 14; past box 4 it is mastered).

    kind 'q': a past question to recall without options (a missed question, or
    an English vocabulary item); kind 'fact': a cloze card from a published
    topic note ("A **monohybrid** cross gives 3 : 1" → "A _____ cross …").
    Front / back are kept as written when the card was made."""
    __tablename__ = 'study_cards'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    subject_id = db.Column(db.Integer, index=True)
    kind = db.Column(db.String(6), nullable=False)            # 'q' | 'fact'
    source = db.Column(db.String(10))                         # 'mistake' | 'vocab' | 'note'
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'))
    fact_key = db.Column(db.String(40))                       # sha1 of the fact (kind 'fact')
    topic = db.Column(db.String(150))
    front = db.Column(db.Text)
    back = db.Column(db.Text)
    box = db.Column(db.Integer, default=0)                    # 0 new / just missed … 5 mastered
    due = db.Column(db.Date, index=True)
    reps = db.Column(db.Integer, default=0)
    lapses = db.Column(db.Integer, default=0)
    last_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (
        db.UniqueConstraint('student_id', 'question_id', name='unique_study_card_q'),
        db.UniqueConstraint('student_id', 'fact_key', name='unique_study_card_fact'),
    )


class StudyPlan(db.Model):
    """A student's study plan for one week (Monday–Sunday): which subject and
    topic to practise each day. Fixed for the week so it doesn't shift under
    them; they can rebuild it."""
    __tablename__ = 'study_plans'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    week = db.Column(db.Date, nullable=False)                 # the Monday
    items = db.Column(db.Text)                                # JSON list
    created_at = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (db.UniqueConstraint('student_id', 'week', name='unique_study_plan'),)


class TopicNote(db.Model):
    """Lesson notes for one topic of a subject, written from that topic's past
    questions and answer keys (by Claude, or by a teacher). Students see them
    only once a teacher has published them."""
    __tablename__ = 'topic_notes'

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False, index=True)
    topic = db.Column(db.String(150), nullable=False)
    body = db.Column(db.Text)                     # simple Markdown (## headings, - bullets, **bold**, \( maths \))
    status = db.Column(db.String(10), default='draft')     # draft | published
    source = db.Column(db.String(10), default='ai')        # ai | staff (edited by a teacher)
    question_count = db.Column(db.Integer, default=0)      # questions on the topic when written
    error = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    updated_by = db.Column(db.Integer)

    __table_args__ = (db.UniqueConstraint('subject_id', 'topic', name='unique_topic_note'),)


class TopicStepTag(db.Model):
    """Which step of a topic's "Learn in steps" path a past question tests,
    matched by Claude or set by a teacher (step_key '' = none of the steps; it
    still comes up in the final "Put it all together" step)."""
    __tablename__ = 'topic_step_tags'

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, nullable=False, index=True)
    topic = db.Column(db.String(150), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                            nullable=False, index=True)
    step_key = db.Column(db.String(80), nullable=False, default='')
    source = db.Column(db.String(8), default='ai')            # ai | staff
    created_at = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (db.UniqueConstraint('subject_id', 'topic', 'question_id', name='unique_topic_step_tag'),)


class StudyNotePlace(db.Model):
    """Where a student stopped reading a topic's notes: the tab, the paragraph at
    the top of the screen and how far into it, so the note opens there again
    (utils/note_places.py). One row per student and topic."""
    __tablename__ = 'study_note_places'
    __table_args__ = (db.UniqueConstraint('student_id', 'subject_id', 'topic', name='unique_study_note_place'),
                      db.Index('ix_study_note_places_student_at', 'student_id', 'updated_at'))

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    subject_id = db.Column(db.Integer, nullable=False)
    topic = db.Column(db.String(150), nullable=False)
    tab = db.Column(db.String(10))              # lesson | tricks | fast | past
    block = db.Column(db.Integer)               # paragraph / list item / heading number in that tab
    frac = db.Column(db.Float)                  # how far into that block (0-1)
    pct = db.Column(db.Integer)                 # how far through the tab (for "62% read")
    label = db.Column(db.String(150))           # the heading above it, shown as "Continue from …"
    updated_at = db.Column(db.DateTime, default=datetime.now)


class StudyNote(db.Model):
    """A student's own short note on a past question, shown when it comes back."""
    __tablename__ = 'study_notes'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                            nullable=False)
    text = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (db.UniqueConstraint('student_id', 'question_id', name='unique_study_note'),)


class QuestionReport(db.Model):
    """'Something's wrong with this question' — from a student while studying
    (or from the AI explainer when the key looks wrong). Staff fix or dismiss."""
    __tablename__ = 'question_reports'

    REASONS = (('wrong_answer', 'The marked answer is wrong'),
               ('broken_text', 'The question is poorly formatted'),
               ('broken_options', 'The options are poorly formatted'),
               ('missing_picture', 'A picture or diagram is missing'),
               ('broken_picture', "The picture won't load"),
               ('unclear_picture', 'The picture is unclear'),
               ('typo', 'Spelling or wording mistake'),
               ('other', 'Something else'))

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'),
                            nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), index=True)   # NULL = AI check
    reason = db.Column(db.String(20), nullable=False)
    note = db.Column(db.String(500))
    status = db.Column(db.String(10), default='open', index=True)    # open | fixed | dismissed
    created_at = db.Column(db.DateTime, default=datetime.now)
    resolved_at = db.Column(db.DateTime)
    resolved_by = db.Column(db.Integer)
    seen_at = db.Column(db.DateTime)     # the student saw the "it's fixed" note

    question = db.relationship('MockJAMBQuestion')

    @property
    def reason_label(self):
        return dict(self.REASONS).get(self.reason, self.reason)


class StudyAssignment(db.Model):
    """Study work a teacher sets: a fixed set of past questions for a class
    (optionally one arm), with a due date."""
    __tablename__ = 'study_assignments'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('school_classes.id'), nullable=False, index=True)
    arm_id = db.Column(db.Integer, db.ForeignKey('class_arms.id'))        # NULL = every arm
    topic = db.Column(db.String(120))
    exam_year = db.Column(db.String(8))
    exam_body = db.Column(db.String(10))
    question_ids = db.Column(db.Text)            # JSON list, the same set for everyone
    total = db.Column(db.Integer, default=0)
    due_date = db.Column(db.Date)
    note = db.Column(db.String(300))
    created_by = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now)

    subject = db.relationship('Subject')


class StudyAssignmentResult(db.Model):
    """One student's go at a piece of study work (their best finished score)."""
    __tablename__ = 'study_assignment_results'

    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey('study_assignments.id', ondelete='CASCADE'),
                              nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    correct = db.Column(db.Integer, default=0)
    total = db.Column(db.Integer, default=0)
    attempts = db.Column(db.Integer, default=0)
    completed_at = db.Column(db.DateTime)

    __table_args__ = (db.UniqueConstraint('assignment_id', 'student_id', name='unique_study_assignment_result'),)


class StudyWeekGoal(db.Model):
    """A student's goal for one week (Monday to Sunday): questions to answer in
    their focus JAMB subject. Fixed when the week's first look sets it, so the
    goal doesn't move about as scores change during the week."""
    __tablename__ = 'study_week_goals'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    week_start = db.Column(db.Date, nullable=False)
    subject_id = db.Column(db.Integer, nullable=False)
    target = db.Column(db.Integer, nullable=False)
    met_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (db.UniqueConstraint('student_id', 'week_start', name='unique_study_week_goal'),)


class StudyRound(db.Model):
    """One finished study set: a practice set, timed quiz, quick drill or a
    Learn-in-steps round. Single answers live in StudyAnswer; this is the
    score for the whole set, so a student can see how each round went."""
    __tablename__ = 'study_rounds'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    subject_id = db.Column(db.Integer, index=True)
    mode = db.Column(db.String(10), nullable=False)     # practice | quiz | drill | steps
    topic = db.Column(db.String(200))
    step = db.Column(db.String(120))                    # the step's label, for Learn in steps
    correct = db.Column(db.Integer, nullable=False, default=0)
    answered = db.Column(db.Integer, nullable=False, default=0)
    asked = db.Column(db.Integer, nullable=False, default=0)
    question_ids = db.Column(db.Text)                   # JSON list of the set's answered questions, for its review
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)


class QuestionFormatFix(db.Model):
    """A student's "Fix the formatting" on a question: the AI's tidied version
    and the question as it was, so staff can see and undo it. Status: proposed
    (shown to the student) | applied | rejected | undone | same | unsafe |
    failed | stale (the question changed before it was saved)."""
    __tablename__ = 'question_format_fixes'

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'), nullable=False,
                            index=True)
    student_id = db.Column(db.Integer, index=True)
    status = db.Column(db.String(10), nullable=False, default='proposed', index=True)
    before = db.Column(db.Text, nullable=False)        # JSON {text, options}
    after = db.Column(db.Text)
    note = db.Column(db.String(200))                   # why a version was refused
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)
    applied_at = db.Column(db.DateTime)
    undone_at = db.Column(db.DateTime)
    undone_by = db.Column(db.Integer)


class QuestionPictureFix(db.Model):
    """A student's "Fix the picture" (utils/picture_fix.py): the question's
    picture before, the cleaned-up and/or redrawn versions made, and the one the
    student picked. Staff can undo it. Status: proposed | applied | rejected |
    undone | failed | stale."""
    __tablename__ = 'question_picture_fixes'

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_questions.id', ondelete='CASCADE'), nullable=False,
                            index=True)
    student_id = db.Column(db.Integer, index=True)
    status = db.Column(db.String(10), nullable=False, default='proposed', index=True)
    before_url = db.Column(db.String(300), nullable=False)
    clean_url = db.Column(db.String(300))
    redraw_url = db.Column(db.String(300))
    chosen = db.Column(db.String(10))                  # clean | redraw
    chosen_url = db.Column(db.String(300))
    note = db.Column(db.String(300))                   # why a version wasn't made
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)
    applied_at = db.Column(db.DateTime)
    undone_at = db.Column(db.DateTime)
    undone_by = db.Column(db.Integer)


class NoteExplanation(db.Model):
    """"Explain this" on a line of a topic's notes (utils/note_explain.py): the
    highlighted text and the AI's explanation, kept so the same line is
    explained once and then shown to everyone free. ``student_id`` is who first
    asked (nothing about them goes to the AI)."""
    __tablename__ = 'note_explanations'

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, index=True)
    topic = db.Column(db.String(200))
    key = db.Column(db.String(40), nullable=False, unique=True)      # sha1 of subject, topic and the text
    text = db.Column(db.Text, nullable=False)
    body = db.Column(db.Text, nullable=False)
    student_id = db.Column(db.Integer, index=True)
    uses = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)


class SavedNoteExplanation(db.Model):
    """An "Explain this" answer a student keeps in their notes: shown under the
    line they asked about (utils/note_saved.py). Points at the shared
    explanation; one row per student and explanation."""
    __tablename__ = 'saved_note_explanations'
    __table_args__ = (db.UniqueConstraint('student_id', 'explanation_id', name='unique_saved_note_explanation'),
                      db.Index('ix_saved_note_explanations_topic', 'student_id', 'subject_id', 'topic'))

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    subject_id = db.Column(db.Integer, nullable=False)
    topic = db.Column(db.String(200), nullable=False)
    explanation_id = db.Column(db.Integer, db.ForeignKey('note_explanations.id', ondelete='CASCADE'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)


class MockJAMBSyllabus(db.Model):
    """A subject's imported JAMB syllabus (one canonical row per subject).

    The curriculum lives in ``MockJAMBSyllabusNode`` (section > topic > item,
    each with a stable code). ``blueprint`` optionally stores the exam draw
    distribution (per-section question counts) as JSON, so how many questions a
    mock draws per section comes from imported data, not hard-coded logic.
    """
    __tablename__ = 'mock_jamb_syllabi'

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False, index=True)
    subject_name = db.Column(db.String(80))
    code = db.Column(db.String(40))          # e.g. 'JAMB-MATH'
    prefix = db.Column(db.String(20))        # stable code prefix, e.g. 'MATH'
    version = db.Column(db.String(20))       # e.g. '2026'
    total_questions = db.Column(db.Integer)  # blueprint total (e.g. 40 / 60)
    blueprint = db.Column(db.Text)           # JSON: [{section,label,count,passage,per_passage}]
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    subject = db.relationship('Subject')
    nodes = db.relationship('MockJAMBSyllabusNode', backref='syllabus',
                            lazy='dynamic', cascade='all, delete-orphan')

    __table_args__ = (
        db.UniqueConstraint('subject_id', name='uq_mock_jamb_syllabus_subject'),
    )


class MockJAMBSyllabusNode(db.Model):
    """One node in a subject's syllabus tree: a section, a topic, or a leaf item.

    ``code`` is the stable identifier (e.g. 'MATH.NUM.1.A') and is unique within
    the syllabus — reconciliation on re-import matches on it, never on the name.
    """
    __tablename__ = 'mock_jamb_syllabus_nodes'

    id = db.Column(db.Integer, primary_key=True)
    syllabus_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_syllabi.id'), nullable=False, index=True)
    parent_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_syllabus_nodes.id'), index=True)
    code = db.Column(db.String(60), nullable=False)     # stable, e.g. 'MATH.NUM.1.A'
    kind = db.Column(db.String(10))                     # 'section' | 'topic' | 'item'
    name = db.Column(db.String(300))
    sort_order = db.Column(db.Integer, default=0)
    # Blueprint hints (mainly on sections): how many questions to draw, whether
    # the section is passage-based and how many questions per passage.
    question_count = db.Column(db.Integer)
    passage = db.Column(db.Boolean, default=False)
    per_passage = db.Column(db.Integer)
    # Which draw blueprint section (see utils.jamb_blueprint) a question tagged
    # to this node — or, if unset here, its nearest ancestor with one set —
    # belongs to. Ties the coded syllabus to the flat `section` field the exam
    # draw actually samples by, so a confident coded classification can also
    # set the right section (see utils.mock_bank_coded_retag). NULL when the
    # mapping hasn't been curated for this node yet — the retagger then leaves
    # `section` untouched, same as before this field existed.
    blueprint_section = db.Column(db.String(40))

    parent = db.relationship('MockJAMBSyllabusNode', remote_side=[id],
                             backref=db.backref('children', lazy='dynamic'))

    __table_args__ = (
        db.UniqueConstraint('syllabus_id', 'code', name='uq_mock_jamb_syllabus_node_code'),
        db.Index('ix_mock_jamb_syllabus_node_kind', 'syllabus_id', 'kind'),
    )


class JambNovel(db.Model):
    """A JAMB recommended novel's library entry: the school's PDF copy, which
    questions students get on it, and its chapters (``JambNovelChapter``).
    Keyed by ``utils.myschool.novel_key`` of the title, so any spelling of the
    title (with or without the author) finds the same row. The novel itself
    (title, author, UTME years) still comes from the catalogue."""
    __tablename__ = 'jamb_novels'

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(120), nullable=False, unique=True)
    title = db.Column(db.String(150), nullable=False)          # "Title — Author" as picked
    # which questions on this novel students get, in study and in Mock JAMB:
    # 'both' (default), 'jamb' (real past questions only), 'school' (the
    # school's practice questions only)
    question_source = db.Column(db.String(10), default='both')
    pdf_name = db.Column(db.String(200))                       # on disk (private uploads folder)
    pdf_original = db.Column(db.String(200))                   # the uploaded file's name
    pdf_size = db.Column(db.Integer)
    pdf_downloadable = db.Column(db.Boolean, default=True)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    updated_by = db.Column(db.Integer)

    chapters = db.relationship('JambNovelChapter', backref='novel', cascade='all, delete-orphan',
                               order_by='JambNovelChapter.number', lazy='dynamic')


class JambNovelChapter(db.Model):
    """One chapter of a novel, pasted by staff, read online by students."""
    __tablename__ = 'jamb_novel_chapters'

    id = db.Column(db.Integer, primary_key=True)
    novel_id = db.Column(db.Integer, db.ForeignKey('jamb_novels.id', ondelete='CASCADE'),
                         nullable=False, index=True)
    number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200))
    body = db.Column(db.Text, nullable=False, default='')
    summary = db.Column(db.Text)                               # optional short version students can read instead
    words = db.Column(db.Integer, default=0)
    published = db.Column(db.Boolean, default=True)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)


class NovelReading(db.Model):
    """Where a student is in the novel: the last place read, how far through
    each chapter they are (by paragraph, so it survives a change of text
    size) and which chapters they finished. One row per student and novel,
    shared by the website and the student app. ``data`` is JSON kept by
    utils/novel_reading.py."""
    __tablename__ = 'novel_reading'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    novel_id = db.Column(db.Integer, db.ForeignKey('jamb_novels.id', ondelete='CASCADE'), nullable=False)
    data = db.Column(db.Text, nullable=False, default='{}')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (db.UniqueConstraint('student_id', 'novel_id', name='unique_novel_reading'),)


class NovelWordMeaning(db.Model):
    """A short meaning of a word as used in the novel, shared by every student.
    ``source``: 'ai' (from the word and its sentence only), 'teacher' (typed by
    staff), 'dict' (offline dictionary, waiting for the AI or a teacher) or
    'pending' (not in the dictionary either). ``sentence`` is where a student
    first met it, so the AI can give the meaning in context later."""
    __tablename__ = 'novel_word_meanings'

    id = db.Column(db.Integer, primary_key=True)
    novel_id = db.Column(db.Integer, db.ForeignKey('jamb_novels.id', ondelete='CASCADE'), nullable=False)
    word = db.Column(db.String(40), nullable=False)
    meaning = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(10), default='ai')
    sentence = db.Column(db.Text)
    lookups = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (db.UniqueConstraint('novel_id', 'word', name='unique_novel_word'),)


class NovelMark(db.Model):
    """A student's highlight on a novel chapter (or its summary), with an
    optional note: what to remember for the exam. Found again on the page by
    its quote (and a few words before it when the quote appears twice)."""
    __tablename__ = 'novel_marks'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    novel_id = db.Column(db.Integer, db.ForeignKey('jamb_novels.id', ondelete='CASCADE'), nullable=False)
    chapter = db.Column(db.Integer, nullable=False)
    view = db.Column(db.String(10), nullable=False, default='full')     # 'full' or 'summary'
    quote = db.Column(db.Text, nullable=False)
    prefix = db.Column(db.String(80), default='')
    color = db.Column(db.String(10), nullable=False, default='key')     # key, quote, char, theme
    note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)


class MockJAMBOfflinePackage(db.Model):
    """A Mock JAMB paper set exported for an offline sitting (Exam Kit on a
    teacher's phone). Keeps every student's drawn paper, so results uploaded
    later are checked and marked against exactly what the student was given."""
    __tablename__ = 'mock_jamb_offline_packages'

    id = db.Column(db.Integer, primary_key=True)
    mock_exam_id = db.Column(db.Integer, db.ForeignKey('mock_jamb_exams.id', ondelete='CASCADE'),
                             nullable=False, index=True)
    nonce = db.Column(db.String(32), nullable=False, unique=True)
    papers = db.Column(db.Text)                     # JSON {student db id: {subject id: [paper entries]}}
    students = db.Column(db.Integer, default=0)
    created_by = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now)
    uploaded = db.Column(db.Integer, default=0)     # results taken in so far
    last_upload_at = db.Column(db.DateTime)
