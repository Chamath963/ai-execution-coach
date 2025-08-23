from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.user import db
from src.models.daily_light_task import DailyLightTask, DailyLightTaskProgress
from datetime import datetime, date

daily_light_tasks_bp = Blueprint('daily_light_tasks', __name__)

@daily_light_tasks_bp.route('/daily-light-tasks', methods=['GET'])
@jwt_required()
def get_daily_light_tasks():
    user_id = get_jwt_identity()
    tasks = DailyLightTask.query.filter_by(user_id=user_id, is_active=True).all()
    return jsonify([task.to_dict() for task in tasks])

@daily_light_tasks_bp.route('/daily-light-tasks', methods=['POST'])
@jwt_required()
def create_daily_light_task():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    task = DailyLightTask(
        user_id=user_id,
        title=data.get('title'),
        description=data.get('description', ''),
        target_count=data.get('target_count', 1),
        template=data.get('template', ''),
        carry_over_rule=data.get('carry_over_rule', 'none')
    )
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify(task.to_dict()), 201

@daily_light_tasks_bp.route('/daily-light-tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_daily_light_task(task_id):
    user_id = get_jwt_identity()
    task = DailyLightTask.query.filter_by(id=task_id, user_id=user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    data = request.get_json()
    task.title = data.get('title', task.title)
    task.description = data.get('description', task.description)
    task.target_count = data.get('target_count', task.target_count)
    task.template = data.get('template', task.template)
    task.carry_over_rule = data.get('carry_over_rule', task.carry_over_rule)
    task.updated_at = datetime.utcnow()
    
    db.session.commit()
    return jsonify(task.to_dict())

@daily_light_tasks_bp.route('/daily-light-tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_daily_light_task(task_id):
    user_id = get_jwt_identity()
    task = DailyLightTask.query.filter_by(id=task_id, user_id=user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    task.is_active = False
    task.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': 'Task deleted successfully'})

@daily_light_tasks_bp.route('/daily-light-tasks/<int:task_id>/increment', methods=['POST'])
@jwt_required()
def increment_task_count(task_id):
    user_id = get_jwt_identity()
    task = DailyLightTask.query.filter_by(id=task_id, user_id=user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    data = request.get_json()
    increment = data.get('increment', 1)
    notes = data.get('notes', '')
    
    # Check if we need to reset for a new day
    today = date.today()
    if task.last_reset_date != today:
        # Apply carry-over rules
        if task.carry_over_rule == 'half':
            task.current_count = max(0, task.current_count // 2)
        elif task.carry_over_rule == 'none':
            task.current_count = 0
        # 'full' means no reset
        
        task.last_reset_date = today
    
    task.current_count += increment
    task.updated_at = datetime.utcnow()
    
    # Log progress
    progress = DailyLightTaskProgress(
        task_id=task_id,
        date=today,
        count=increment,
        notes=notes
    )
    
    db.session.add(progress)
    db.session.commit()
    
    return jsonify(task.to_dict())

@daily_light_tasks_bp.route('/daily-light-tasks/<int:task_id>/progress', methods=['GET'])
@jwt_required()
def get_task_progress(task_id):
    user_id = get_jwt_identity()
    task = DailyLightTask.query.filter_by(id=task_id, user_id=user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    progress = DailyLightTaskProgress.query.filter_by(task_id=task_id).order_by(DailyLightTaskProgress.date.desc()).limit(30).all()
    
    return jsonify({
        'task': task.to_dict(),
        'progress': [p.to_dict() for p in progress]
    })

