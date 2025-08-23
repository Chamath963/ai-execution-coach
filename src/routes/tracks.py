from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.user import db
from src.models.track import Track
from src.models.task import Task
from datetime import datetime

tracks_bp = Blueprint('tracks', __name__)

@tracks_bp.route('/tracks', methods=['GET'])
@jwt_required()
def get_tracks():
    user_id = get_jwt_identity()
    tracks = Track.query.filter_by(user_id=user_id).filter(Track.status != 'deleted').all()
    return jsonify([track.to_dict() for track in tracks])

@tracks_bp.route('/tracks/active', methods=['GET'])
@jwt_required()
def get_active_tracks():
    user_id = get_jwt_identity()
    tracks = Track.query.filter_by(user_id=user_id, status='active').all()
    return jsonify([track.to_dict() for track in tracks])

@tracks_bp.route('/tracks', methods=['POST'])
@jwt_required()
def create_track():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    track = Track(
        user_id=user_id,
        title=data.get('title'),
        description=data.get('description', ''),
        status=data.get('status', 'active'),
        is_primary=data.get('is_primary', False)
    )
    
    db.session.add(track)
    db.session.commit()
    
    return jsonify(track.to_dict()), 201

@tracks_bp.route('/tracks/<int:track_id>', methods=['GET'])
@jwt_required()
def get_track(track_id):
    user_id = get_jwt_identity()
    track = Track.query.filter_by(id=track_id, user_id=user_id).first()
    
    if not track:
        return jsonify({'error': 'Track not found'}), 404
    
    return jsonify(track.to_dict())

@tracks_bp.route('/tracks/<int:track_id>', methods=['PUT'])
@jwt_required()
def update_track(track_id):
    user_id = get_jwt_identity()
    track = Track.query.filter_by(id=track_id, user_id=user_id).first()
    
    if not track:
        return jsonify({'error': 'Track not found'}), 404
    
    data = request.get_json()
    track.title = data.get('title', track.title)
    track.description = data.get('description', track.description)
    track.status = data.get('status', track.status)
    track.is_primary = data.get('is_primary', track.is_primary)
    track.updated_at = datetime.utcnow()
    
    if data.get('status') == 'completed' and not track.completed_at:
        track.completed_at = datetime.utcnow()
    
    db.session.commit()
    return jsonify(track.to_dict())

@tracks_bp.route('/tracks/<int:track_id>', methods=['DELETE'])
@jwt_required()
def delete_track(track_id):
    user_id = get_jwt_identity()
    track = Track.query.filter_by(id=track_id, user_id=user_id).first()
    
    if not track:
        return jsonify({'error': 'Track not found'}), 404
    
    track.status = 'deleted'
    track.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': 'Track deleted successfully'})

@tracks_bp.route('/tracks/<int:track_id>/tasks/today', methods=['GET'])
@jwt_required()
def get_today_tasks(track_id):
    """Get primary task and supporting tasks for today"""
    user_id = get_jwt_identity()
    track = Track.query.filter_by(id=track_id, user_id=user_id).first()
    
    if not track:
        return jsonify({'error': 'Track not found'}), 404
    
    # Get primary task
    primary_task = Task.query.filter_by(track_id=track_id, is_primary=True, status='pending').first()
    
    # Get supporting tasks
    supporting_tasks = Task.query.filter_by(track_id=track_id, is_supporting=True, status='pending').limit(3).all()
    
    return jsonify({
        'track': track.to_dict(),
        'primary_task': primary_task.to_dict() if primary_task else None,
        'supporting_tasks': [task.to_dict() for task in supporting_tasks]
    })

