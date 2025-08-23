from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.user import db
from src.models.future_item import FutureItem
from src.models.track import Track
from datetime import datetime

future_items_bp = Blueprint('future_items', __name__)

@future_items_bp.route('/future-items', methods=['GET'])
@jwt_required()
def get_future_items():
    user_id = get_jwt_identity()
    items = FutureItem.query.filter_by(user_id=user_id).filter(FutureItem.status != 'cancelled').order_by(FutureItem.priority.desc()).all()
    return jsonify([item.to_dict() for item in items])

@future_items_bp.route('/future-items', methods=['POST'])
@jwt_required()
def create_future_item():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    item = FutureItem(
        user_id=user_id,
        title=data.get('title'),
        description=data.get('description', ''),
        priority=data.get('priority', 0),
        estimated_duration=data.get('estimated_duration', ''),
        dependencies=data.get('dependencies', ''),
        status=data.get('status', 'planned')
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify(item.to_dict()), 201

@future_items_bp.route('/future-items/<int:item_id>', methods=['PUT'])
@jwt_required()
def update_future_item(item_id):
    user_id = get_jwt_identity()
    item = FutureItem.query.filter_by(id=item_id, user_id=user_id).first()
    
    if not item:
        return jsonify({'error': 'Future item not found'}), 404
    
    data = request.get_json()
    item.title = data.get('title', item.title)
    item.description = data.get('description', item.description)
    item.priority = data.get('priority', item.priority)
    item.estimated_duration = data.get('estimated_duration', item.estimated_duration)
    item.dependencies = data.get('dependencies', item.dependencies)
    item.status = data.get('status', item.status)
    item.updated_at = datetime.utcnow()
    
    db.session.commit()
    return jsonify(item.to_dict())

@future_items_bp.route('/future-items/<int:item_id>', methods=['DELETE'])
@jwt_required()
def delete_future_item(item_id):
    user_id = get_jwt_identity()
    item = FutureItem.query.filter_by(id=item_id, user_id=user_id).first()
    
    if not item:
        return jsonify({'error': 'Future item not found'}), 404
    
    item.status = 'cancelled'
    item.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': 'Future item deleted successfully'})

@future_items_bp.route('/future-items/<int:item_id>/promote', methods=['POST'])
@jwt_required()
def promote_future_item(item_id):
    user_id = get_jwt_identity()
    item = FutureItem.query.filter_by(id=item_id, user_id=user_id).first()
    
    if not item:
        return jsonify({'error': 'Future item not found'}), 404
    
    if item.status == 'promoted':
        return jsonify({'error': 'Item already promoted'}), 400
    
    # Create a new track from the future item
    track = Track(
        user_id=user_id,
        title=item.title,
        description=item.description,
        status='active'
    )
    
    db.session.add(track)
    db.session.flush()  # Get the track ID
    
    # Update future item
    item.status = 'promoted'
    item.promoted_track_id = track.id
    item.promoted_at = datetime.utcnow()
    item.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Future item promoted to active track successfully',
        'track': track.to_dict(),
        'future_item': item.to_dict()
    })

