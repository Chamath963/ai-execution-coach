from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.user import db, User
from src.models.task import Task
from src.models.track import Track
from datetime import datetime

tasks_bp = Blueprint('tasks', __name__)

@tasks_bp.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    user_id = get_jwt_identity()
    track_id = request.args.get('track_id')
    
    query = Task.query.join(Track).filter(Track.user_id == user_id)
    
    if track_id:
        query = query.filter(Task.track_id == track_id)
    
    tasks = query.all()
    return jsonify([task.to_dict() for task in tasks])

@tasks_bp.route('/tasks', methods=['POST'])
@jwt_required()
def create_task():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Verify track belongs to user
    track = Track.query.filter_by(id=data.get('track_id'), user_id=user_id).first()
    if not track:
        return jsonify({'error': 'Track not found'}), 404
    
    task = Task(
        track_id=data.get('track_id'),
        title=data.get('title'),
        description=data.get('description', ''),
        definition_of_done=data.get('definition_of_done', ''),
        why_now=data.get('why_now', ''),
        status=data.get('status', 'pending'),
        priority=data.get('priority', 0),
        is_primary=data.get('is_primary', False),
        is_supporting=data.get('is_supporting', False),
        parent_task_id=data.get('parent_task_id'),
        due_date=datetime.fromisoformat(data['due_date']) if data.get('due_date') else None
    )
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify(task.to_dict()), 201

@tasks_bp.route('/tasks/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.join(Track).filter(Task.id == task_id, Track.user_id == user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    return jsonify(task.to_dict())

@tasks_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.join(Track).filter(Task.id == task_id, Track.user_id == user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    data = request.get_json()
    task.title = data.get('title', task.title)
    task.description = data.get('description', task.description)
    task.definition_of_done = data.get('definition_of_done', task.definition_of_done)
    task.why_now = data.get('why_now', task.why_now)
    task.status = data.get('status', task.status)
    task.priority = data.get('priority', task.priority)
    task.is_primary = data.get('is_primary', task.is_primary)
    task.is_supporting = data.get('is_supporting', task.is_supporting)
    task.updated_at = datetime.utcnow()
    
    if data.get('status') == 'completed' and not task.completed_at:
        task.completed_at = datetime.utcnow()
    
    if data.get('due_date'):
        task.due_date = datetime.fromisoformat(data['due_date'])
    
    db.session.commit()
    return jsonify(task.to_dict())

@tasks_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.join(Track).filter(Task.id == task_id, Track.user_id == user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    db.session.delete(task)
    db.session.commit()
    
    return jsonify({'message': 'Task deleted successfully'})

@tasks_bp.route('/tasks/<int:task_id>/subtasks', methods=['GET'])
@jwt_required()
def get_subtasks(task_id):
    user_id = get_jwt_identity()
    task = Task.query.join(Track).filter(Task.id == task_id, Track.user_id == user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    subtasks = Task.query.filter_by(parent_task_id=task_id).all()
    return jsonify([subtask.to_dict() for subtask in subtasks])

