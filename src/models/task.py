from src.models.user import db
from datetime import datetime

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    track_id = db.Column(db.Integer, db.ForeignKey('track.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    definition_of_done = db.Column(db.Text)
    why_now = db.Column(db.Text)
    status = db.Column(db.String(50), default='pending')  # pending, in_progress, completed, blocked
    priority = db.Column(db.Integer, default=0)  # Higher number = higher priority
    is_primary = db.Column(db.Boolean, default=False)
    is_supporting = db.Column(db.Boolean, default=False)
    parent_task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    due_date = db.Column(db.DateTime)

    # Self-referential relationship for subtasks
    subtasks = db.relationship('Task', backref=db.backref('parent_task', remote_side=[id]), lazy=True)

    def __repr__(self):
        return f'<Task {self.title}>'

    def to_dict(self):
        return {
            'id': self.id,
            'track_id': self.track_id,
            'title': self.title,
            'description': self.description,
            'definition_of_done': self.definition_of_done,
            'why_now': self.why_now,
            'status': self.status,
            'priority': self.priority,
            'is_primary': self.is_primary,
            'is_supporting': self.is_supporting,
            'parent_task_id': self.parent_task_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'subtasks': [subtask.to_dict() for subtask in self.subtasks] if hasattr(self, 'subtasks') else []
        }

