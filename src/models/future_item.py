from src.models.user import db
from datetime import datetime

class FutureItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.Integer, default=0)  # Higher number = higher priority
    estimated_duration = db.Column(db.String(100))  # e.g., "2 weeks", "1 month"
    dependencies = db.Column(db.Text)  # JSON string of dependency IDs
    status = db.Column(db.String(50), default='planned')  # planned, promoted, cancelled
    promoted_track_id = db.Column(db.Integer, db.ForeignKey('track.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    promoted_at = db.Column(db.DateTime)

    def __repr__(self):
        return f'<FutureItem {self.title}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'estimated_duration': self.estimated_duration,
            'dependencies': self.dependencies,
            'status': self.status,
            'promoted_track_id': self.promoted_track_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'promoted_at': self.promoted_at.isoformat() if self.promoted_at else None
        }

