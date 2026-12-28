"""SQLAlchemy models — settings (split from the former models/models.py).
Base names (db, local_now, EncryptedString, …) come from the package __init__;
sibling models are referenced lazily inside methods as in the original."""
from models.models import *  # noqa: F401,F403


class _Row:
    """A setting's value as read, kept for the request (not tied to the session)."""
    __slots__ = ('value', 'value_type')

    def __init__(self, value, value_type):
        self.value, self.value_type = value, value_type


def _settings_memo():
    """This request's remembered settings, or None outside a request."""
    try:
        from flask import g, has_request_context
        if not has_request_context():
            return None
        return g.__dict__.setdefault('_school_settings_memo', {})
    except Exception:
        return None


def forget_settings():
    """Drop the remembered settings (after changing rows directly)."""
    memo = _settings_memo()
    if memo is not None:
        memo.clear()


class SchoolSettings(db.Model):
    """Flexible key-value configuration for school settings"""
    __tablename__ = 'school_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=False)
    value_type = db.Column(db.String(20), default='string')  # string, int, float, bool, json
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=local_now)
    updated_at = db.Column(db.DateTime, default=local_now, onupdate=local_now)
    
    @staticmethod
    def get(key, default=None):
        """Get a setting value by key. Remembered for the rest of the request
        (a page can ask for the same setting dozens of times); ``set`` forgets it."""
        memo = _settings_memo()
        if memo is not None and key in memo:
            setting = memo[key]
        else:
            setting = SchoolSettings.query.filter_by(key=key).first()
            if memo is not None:
                memo[key] = _Row(setting.value, setting.value_type) if setting else None
        if not setting:
            return default

        # Convert based on type
        if setting.value_type == 'int':
            return int(setting.value)
        elif setting.value_type == 'float':
            return float(setting.value)
        elif setting.value_type == 'bool':
            return setting.value.lower() in ('true', '1', 'yes')
        elif setting.value_type == 'json':
            import json
            return json.loads(setting.value)
        return setting.value
    
    @staticmethod
    def set(key, value, value_type='string', description=None):
        """Set a setting value"""
        import json
        memo = _settings_memo()
        if memo is not None:
            memo.pop(key, None)
        setting = SchoolSettings.query.filter_by(key=key).first()
        
        # Convert value to string for storage
        if value_type == 'json':
            str_value = json.dumps(value)
        elif value_type == 'bool':
            str_value = 'true' if value else 'false'
        else:
            str_value = str(value)
        
        if setting:
            setting.value = str_value
            setting.value_type = value_type
            if description:
                setting.description = description
        else:
            setting = SchoolSettings(
                key=key, 
                value=str_value, 
                value_type=value_type,
                description=description
            )
            db.session.add(setting)
        
        db.session.commit()
        return setting
    
    def __repr__(self):
        return f'<SchoolSettings {self.key}={self.value}>'


class AuditLog(db.Model):
    """Records who performed sensitive/administrative actions."""
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)            # stable actor id (None for legacy admin)
    user = db.Column(db.String(100))           # actor display name at the time
    role = db.Column(db.String(30))            # actor position/role at the time
    action = db.Column(db.String(80), nullable=False)
    # What the action was performed on (for "who did what to what").
    target_type = db.Column(db.String(40))     # e.g. 'student', 'payment'
    target_id = db.Column(db.Integer)
    target_label = db.Column(db.String(150))   # human label, e.g. the name
    branch_id = db.Column(db.Integer)          # branch context at the time
    detail = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    user_agent = db.Column(db.String(300))     # device/browser the action came from
    created_at = db.Column(db.DateTime, default=local_now)

    def __repr__(self):
        return f'<AuditLog {self.action} by {self.user}>'


# --- Audit log is append-only -------------------------------------------------
# The audit trail is evidence: nobody may delete or alter a row. This engine-level
# guard blocks any DELETE/UPDATE DML targeting audit_logs — covering the ORM
# unit-of-work (session.delete + flush), bulk Query.delete()/update(), and
# db.session.execute(delete(...)). Raw text() SQL is caught by the Postgres
# BEFORE DELETE/UPDATE trigger installed at startup (see the migration).
from sqlalchemy import event as _sa_event
from sqlalchemy.engine import Engine as _Engine
from sqlalchemy.sql import dml as _dml


class AuditLogImmutableError(Exception):
    """Raised when code tries to delete or modify an audit_logs row."""


@_sa_event.listens_for(_Engine, 'before_execute')
def _audit_block_mutations(conn, clauseelement, multiparams, params, execution_options):
    if isinstance(clauseelement, (_dml.Delete, _dml.Update)):
        table = getattr(clauseelement, 'table', None)
        if getattr(table, 'name', None) == 'audit_logs':
            op = 'deletion' if isinstance(clauseelement, _dml.Delete) else 'modification'
            raise AuditLogImmutableError(f'audit_logs is append-only; {op} is not permitted')


class RateLimitHit(db.Model):
    """One row per throttled attempt (login/abuse). Shared across workers so the
    rate limit can't be bypassed by spreading attempts. `ts` is epoch seconds."""
    __tablename__ = 'rate_limit_hits'

    id = db.Column(db.Integer, primary_key=True)
    rkey = db.Column(db.String(120), nullable=False)
    ts = db.Column(db.Float, nullable=False)
