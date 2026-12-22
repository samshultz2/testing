"""Problems the EduSyncra apps hit on phones, for staff to see (Settings →
App problems). No names, IDs or sign-in details are kept: only the app and
its version, the phone model, Android version, the screen, and the error
(scrubbed of anything that looks like an email, phone number or token). The
same error is counted on one row instead of stored again."""
from models.models import db, local_now


class AppErrorReport(db.Model):
    __tablename__ = 'app_error_reports'

    id = db.Column(db.Integer, primary_key=True)
    fingerprint = db.Column(db.String(40), nullable=False, unique=True)
    app = db.Column(db.String(10), nullable=False)          # student | staff
    kind = db.Column(db.String(10), default='error')        # crash | error
    message = db.Column(db.String(500))
    stack = db.Column(db.Text)
    screen = db.Column(db.String(60))
    app_version = db.Column(db.String(20))
    update_id = db.Column(db.String(12))
    platform = db.Column(db.String(20))
    os_version = db.Column(db.String(20))
    device = db.Column(db.String(80))
    count = db.Column(db.Integer, default=1)
    phones = db.Column(db.Text, default='')                 # distinct phone models seen, comma-separated
    first_at = db.Column(db.DateTime, default=local_now)
    last_at = db.Column(db.DateTime, default=local_now, index=True)
    resolved_at = db.Column(db.DateTime)
