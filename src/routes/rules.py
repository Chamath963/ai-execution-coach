from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.user import db
from src.models.rule import Rule
from datetime import datetime

rules_bp = Blueprint('rules', __name__)

@rules_bp.route('/rules', methods=['GET'])
@jwt_required()
def get_rules():
    user_id = get_jwt_identity()
    rules = Rule.query.filter_by(user_id=user_id, is_active=True).all()
    return jsonify([rule.to_dict() for rule in rules])

@rules_bp.route('/rules', methods=['POST'])
@jwt_required()
def create_rule():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    rule = Rule(
        user_id=user_id,
        title=data.get('title'),
        description=data.get('description', ''),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(rule)
    db.session.commit()
    
    return jsonify(rule.to_dict()), 201

@rules_bp.route('/rules/<int:rule_id>', methods=['PUT'])
@jwt_required()
def update_rule(rule_id):
    user_id = get_jwt_identity()
    rule = Rule.query.filter_by(id=rule_id, user_id=user_id).first()
    
    if not rule:
        return jsonify({'error': 'Rule not found'}), 404
    
    data = request.get_json()
    rule.title = data.get('title', rule.title)
    rule.description = data.get('description', rule.description)
    rule.is_active = data.get('is_active', rule.is_active)
    rule.updated_at = datetime.utcnow()
    
    db.session.commit()
    return jsonify(rule.to_dict())

@rules_bp.route('/rules/<int:rule_id>', methods=['DELETE'])
@jwt_required()
def delete_rule(rule_id):
    user_id = get_jwt_identity()
    rule = Rule.query.filter_by(id=rule_id, user_id=user_id).first()
    
    if not rule:
        return jsonify({'error': 'Rule not found'}), 404
    
    rule.is_active = False
    rule.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': 'Rule deleted successfully'})

@rules_bp.route('/rules/daily', methods=['GET'])
@jwt_required()
def get_daily_rule():
    """Get a random active rule for daily popup"""
    user_id = get_jwt_identity()
    rules = Rule.query.filter_by(user_id=user_id, is_active=True).all()
    
    if not rules:
        return jsonify({'error': 'No active rules found'}), 404
    
    # For simplicity, return the first rule. In a real app, you might want to randomize or use other logic
    return jsonify(rules[0].to_dict())

