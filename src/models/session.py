from src.models.user import db
from datetime import datetime

class Session(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    track_id = db.Column(db.Integer, db.ForeignKey('track.id'), nullable=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=True)
    duration_minutes = db.Column(db.Integer, default=25)  # Planned duration
    actual_duration_minutes = db.Column(db.Integer)  # Actual duration
    status = db.Column(db.String(50), default='planned')  # planned, active, completed, cancelled
    notes = db.Column(db.Text)
    what_moved_forward = db.Column(db.Text)
    blockers = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)

    def __repr__(self):
        return f'<Session {self.id} - {self.status}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'track_id': self.track_id,
            'task_id': self.task_id,
            'duration_minutes': self.duration_minutes,
            'actual_duration_minutes': self.actual_duration_minutes,
            'status': self.status,
            'notes': self.notes,
            'what_moved_forward': self.what_moved_forward,
            'blockers': self.blockers,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

