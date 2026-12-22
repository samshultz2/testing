"""Challenge a friend: two classmates answer the same 10 past questions and
compare scores. Created on first use (see utils.study_challenge)."""
from models.models import db, local_now


class StudyChallenge(db.Model):
    __tablename__ = 'study_challenges'

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    friend_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    question_ids = db.Column(db.Text, nullable=False)          # JSON list, same order for both
    created_at = db.Column(db.DateTime, default=local_now)
    expires_at = db.Column(db.DateTime)
    declined_at = db.Column(db.DateTime)


class StudyChallengeEntry(db.Model):
    __tablename__ = 'study_challenge_entries'
    __table_args__ = (db.UniqueConstraint('challenge_id', 'student_id', name='uq_challenge_entry'),)

    id = db.Column(db.Integer, primary_key=True)
    challenge_id = db.Column(db.Integer, db.ForeignKey('study_challenges.id'), nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    answers = db.Column(db.Text)                               # JSON {question_id: letter}
    score = db.Column(db.Integer, default=0)
    seconds = db.Column(db.Integer)
    finished_at = db.Column(db.DateTime, default=local_now)
