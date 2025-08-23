from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.user import db, User
from src.models.session import Session
from src.models.track import Track
from src.models.task import Task
from datetime import datetime, timedelta

sessions_bp = Blueprint('sessions', __name__)

@sessions_bp.route('/sessions', methods=['GET'])
@jwt_required()
def get_sessions():
    user_id = get_jwt_identity()
    sessions = Session.query.filter_by(user_id=user_id).order_by(Session.created_at.desc()).limit(50).all()
    return jsonify([session.to_dict() for session in sessions])

@sessions_bp.route('/sessions/stats', methods=['GET'])
@jwt_required()
def get_session_stats():
    user_id = get_jwt_identity()
    
    # Get sessions from last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    sessions = Session.query.filter_by(user_id=user_id).filter(Session.created_at >= thirty_days_ago).all()
    
    completed_sessions = [s for s in sessions if s.status == 'completed']
    total_minutes = sum(s.actual_duration_minutes or 0 for s in completed_sessions)
    
    # Calculate streak (consecutive days with at least one session)
    streak = 0
    current_date = datetime.utcnow().date()
    
    while True:
        day_sessions = [s for s in completed_sessions if s.completed_at and s.completed_at.date() == current_date]
        if not day_sessions:
            break
        streak += 1
        current_date -= timedelta(days=1)
    
    return jsonify({
        'total_sessions': len(completed_sessions),
        'total_minutes': total_minutes,
        'average_session_length': total_minutes / len(completed_sessions) if completed_sessions else 0,
        'current_streak': streak,
        'sessions_this_week': len([s for s in completed_sessions if s.completed_at and s.completed_at >= datetime.utcnow() - timedelta(days=7)])
    })

@sessions_bp.route('/sessions', methods=['POST'])
@jwt_required()
def create_session():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Verify track and task belong to user if provided
    if data.get('track_id'):
        track = Track.query.filter_by(id=data['track_id'], user_id=user_id).first()
        if not track:
            return jsonify({'error': 'Track not found'}), 404
    
    if data.get('task_id'):
        task = Task.query.join(Track).filter(Task.id == data['task_id'], Track.user_id == user_id).first()
        if not task:
            return jsonify({'error': 'Task not found'}), 404
    
    session = Session(
        user_id=user_id,
        track_id=data.get('track_id'),
        task_id=data.get('task_id'),
        duration_minutes=data.get('duration_minutes', 25),
        status='planned'
    )
    
    db.session.add(session)
    db.session.commit()
    
    return jsonify(session.to_dict()), 201

@sessions_bp.route('/sessions/<int:session_id>/start', methods=['POST'])
@jwt_required()
def start_session(session_id):
    user_id = get_jwt_identity()
    session = Session.query.filter_by(id=session_id, user_id=user_id).first()
    
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    
    if session.status != 'planned':
        return jsonify({'error': 'Session already started or completed'}), 400
    
    session.status = 'active'
    session.started_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify(session.to_dict())

@sessions_bp.route('/sessions/<int:session_id>/complete', methods=['POST'])
@jwt_required()
def complete_session(session_id):
    user_id = get_jwt_identity()
    session = Session.query.filter_by(id=session_id, user_id=user_id).first()
    
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    
    if session.status != 'active':
        return jsonify({'error': 'Session not active'}), 400
    
    data = request.get_json()
    
    session.status = 'completed'
    session.completed_at = datetime.utcnow()
    session.what_moved_forward = data.get('what_moved_forward', '')
    session.blockers = data.get('blockers', '')
    session.notes = data.get('notes', '')
    
    # Calculate actual duration
    if session.started_at:
        duration = session.completed_at - session.started_at
        session.actual_duration_minutes = int(duration.total_seconds() / 60)
    
    db.session.commit()
    
    return jsonify(session.to_dict())

@sessions_bp.route('/sessions/<int:session_id>', methods=['DELETE'])
@jwt_required()
def cancel_session(session_id):
    user_id = get_jwt_identity()
    session = Session.query.filter_by(id=session_id, user_id=user_id).first()
    
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    
    session.status = 'cancelled'
    db.session.commit()
    
    return jsonify({'message': 'Session cancelled successfully'})

