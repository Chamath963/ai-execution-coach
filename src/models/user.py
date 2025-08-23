from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    last_popup_shown = db.Column(db.Date)
    
    # Relationships
    rules = db.relationship('Rule', backref='user', lazy=True, cascade='all, delete-orphan')
    tracks = db.relationship('Track', backref='user', lazy=True, cascade='all, delete-orphan')
    daily_light_tasks = db.relationship('DailyLightTask', backref='user', lazy=True, cascade='all, delete-orphan')
    advices = db.relationship('Advice', backref='user', lazy=True, cascade='all, delete-orphan')
    future_items = db.relationship('FutureItem', backref='user', lazy=True, cascade='all, delete-orphan')
    sessions = db.relationship('Session', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
