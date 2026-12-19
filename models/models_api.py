"""Sign-in tokens for the EduSyncra mobile app (``/api/v1``).

The app never uses the website's session cookie: it sends
``Authorization: Bearer <token>``. Only a SHA-256 of the token is stored, so a
database leak does not leak working tokens. A token stops working when it is
revoked (sign out / admin), when the student is deactivated, when the
student's portal password changes, or after ``IDLE_DAYS`` without use.
"""
from models.models import db, local_now


class ApiToken(db.Model):
    __tablename__ = 'api_tokens'

    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(20), nullable=False, default='student')   # student | staff
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), index=True)   # staff app
    token_hash = db.Column(db.String(64), nullable=False, unique=True)
    # Short fingerprint of the password hash at sign-in: a password change
    # (by the student or a teacher's reset) signs every phone out.
    pw_mark = db.Column(db.String(16))
    device = db.Column(db.String(120))
    platform = db.Column(db.String(20))
    app_version = db.Column(db.String(20))
    # Staff app: the phone's Expo push token, so the bell reaches the phone.
    # Tied to this sign-in, so signing out (or a revoked token) stops pushes.
    push_token = db.Column(db.String(200), index=True)
    created_at = db.Column(db.DateTime, default=local_now)
    last_used_at = db.Column(db.DateTime, default=local_now)
    revoked_at = db.Column(db.DateTime)

    student = db.relationship('Student')
    user = db.relationship('User')

    def __repr__(self):
        return f'<ApiToken {self.kind}:{self.student_id or self.user_id} {"revoked" if self.revoked_at else "live"}>'
