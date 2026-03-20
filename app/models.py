from datetime import datetime, timezone
import secrets
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    api_token = db.Column(db.String(64), unique=True, index=True, nullable=True)

    time_entries = db.relationship(
        'TimeEntry',
        backref='user',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def generate_api_token(self):
        self.api_token = secrets.token_hex(32)
        return self.api_token

    def __repr__(self):
        return f'<User {self.username}>'


class TimeEntry(db.Model):
    __tablename__ = 'time_entries'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False, default='')
    start_time = db.Column(db.DateTime, nullable=True)
    end_time = db.Column(db.DateTime, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True, default=0)
    status = db.Column(db.String(20), nullable=False, default='Idle')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def start_timer(self):
        self.start_time = datetime.now(timezone.utc)
        self.status = 'InProgress'

    def stop_timer(self):
        now = datetime.now(timezone.utc)
        self.end_time = now

        start = self.start_time
        if start.tzinfo is None:
            start = start.replace(tzinfo=timezone.utc)

        delta = now - start
        self.duration_seconds = (self.duration_seconds or 0) + max(0, int(delta.total_seconds()))
        self.status = 'Done'

    def __repr__(self):
        return f'<TimeEntry {self.id}>'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
