"""Calls staff make to a student's parents, logged from the staff app (also
with no connection, sent later). The note is for the school's own follow-up:
who rang, which contact, when, and how it went."""
from models.models import db, local_now


class ParentCallLog(db.Model):
    __tablename__ = 'parent_call_logs'

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(40), nullable=False, unique=True)     # made on the phone: a resend is not saved twice
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), index=True)
    contact_name = db.Column(db.String(120))
    contact_phone = db.Column(db.String(40))
    relationship = db.Column(db.String(40))
    outcome = db.Column(db.String(20), default='spoke')             # spoke | no_answer | busy | wrong_number | message
    reason = db.Column(db.String(40))                               # absence | behaviour | academics | health | other
    note = db.Column(db.Text)
    called_at = db.Column(db.DateTime, nullable=False, default=local_now, index=True)
    created_at = db.Column(db.DateTime, default=local_now)

    user = db.relationship('User', foreign_keys=[user_id])
