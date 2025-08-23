from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.user import db, User
from src.models.advice import Advice
from src.models.task import Task
from src.models.track import Track
from datetime import datetime

advices_bp = Blueprint('advices', __name__)

@advices_bp.route('/advices', methods=['GET'])
@jwt_required()
def get_advices():
    user_id = get_jwt_identity()
    advices = Advice.query.filter_by(user_id=user_id).order_by(Advice.created_at.desc()).all()
    return jsonify([advice.to_dict() for advice in advices])

@advices_bp.route('/advices/pinned', methods=['GET'])
@jwt_required()
def get_pinned_advices():
    user_id = get_jwt_identity()
    advices = Advice.query.filter_by(user_id=user_id, is_pinned=True).order_by(Advice.created_at.desc()).all()
    return jsonify([advice.to_dict() for advice in advices])

@advices_bp.route('/advices', methods=['POST'])
@jwt_required()
def create_advice():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    advice = Advice(
        user_id=user_id,
        title=data.get('title'),
        content=data.get('content'),
        source=data.get('source', 'user'),
        is_pinned=data.get('is_pinned', False)
    )
    
    db.session.add(advice)
    db.session.commit()
    
    return jsonify(advice.to_dict()), 201

@advices_bp.route('/advices/<int:advice_id>', methods=['PUT'])
@jwt_required()
def update_advice(advice_id):
    user_id = get_jwt_identity()
    advice = Advice.query.filter_by(id=advice_id, user_id=user_id).first()
    
    if not advice:
        return jsonify({'error': 'Advice not found'}), 404
    
    data = request.get_json()
    advice.title = data.get('title', advice.title)
    advice.content = data.get('content', advice.content)
    advice.is_pinned = data.get('is_pinned', advice.is_pinned)
    advice.updated_at = datetime.utcnow()
    
    db.session.commit()
    return jsonify(advice.to_dict())

@advices_bp.route('/advices/<int:advice_id>', methods=['DELETE'])
@jwt_required()
def delete_advice(advice_id):
    user_id = get_jwt_identity()
    advice = Advice.query.filter_by(id=advice_id, user_id=user_id).first()
    
    if not advice:
        return jsonify({'error': 'Advice not found'}), 404
    
    db.session.delete(advice)
    db.session.commit()
    
    return jsonify({'message': 'Advice deleted successfully'})

@advices_bp.route('/advices/<int:advice_id>/convert-to-task', methods=['POST'])
@jwt_required()
def convert_advice_to_task(advice_id):
    user_id = get_jwt_identity()
    advice = Advice.query.filter_by(id=advice_id, user_id=user_id).first()
    
    if not advice:
        return jsonify({'error': 'Advice not found'}), 404
    
    data = request.get_json()
    track_id = data.get('track_id')
    
    # Verify track belongs to user
    track = Track.query.filter_by(id=track_id, user_id=user_id).first()
    if not track:
        return jsonify({'error': 'Track not found'}), 404
    
    # Create task from advice
    task = Task(
        track_id=track_id,
        title=advice.title,
        description=advice.content,
        status='pending',
        priority=0
    )
    
    db.session.add(task)
    db.session.flush()  # Get the task ID
    
    # Mark advice as converted
    advice.is_converted = True
    advice.converted_task_id = task.id
    advice.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Advice converted to task successfully',
        'task': task.to_dict(),
        'advice': advice.to_dict()
    })

