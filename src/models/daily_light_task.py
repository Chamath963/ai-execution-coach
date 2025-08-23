from src.models.user import db
from datetime import datetime, date

class DailyLightTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    target_count = db.Column(db.Integer, default=1)
    current_count = db.Column(db.Integer, default=0)
    template = db.Column(db.Text)  # Template for quick actions
    carry_over_rule = db.Column(db.String(50), default='none')  # none, half, full
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_reset_date = db.Column(db.Date, default=date.today)

    # Relationships
    progress_logs = db.relationship('DailyLightTaskProgress', backref='task', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<DailyLightTask {self.title}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'target_count': self.target_count,
            'current_count': self.current_count,
            'template': self.template,
            'carry_over_rule': self.carry_over_rule,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_reset_date': self.last_reset_date.isoformat() if self.last_reset_date else None
        }

class DailyLightTaskProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('daily_light_task.id'), nullable=False)
    date = db.Column(db.Date, default=date.today)
    count = db.Column(db.Integer, default=0)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<DailyLightTaskProgress {self.task_id} - {self.date}>'

    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'date': self.date.isoformat() if self.date else None,
            'count': self.count,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

