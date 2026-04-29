from flask import Blueprint, jsonify, request
from models.user_profile import UserProfile
from extensions import db
from services.ai_service import generate_workout_plan

user = Blueprint('user', __name__, url_prefix='/api/user')

@user.route('/profile', methods=['GET'])
def get_profile():
    profile = UserProfile.query.first()
    if profile:
        return jsonify(profile.to_dict())
    return jsonify({'message': 'No profile found'}), 404

@user.route('/profile', methods=['POST'])
def create_profile():
    data = request.get_json()
    
    profile = UserProfile.query.first()
    if not profile:
        profile = UserProfile()
    
    profile.name = data.get('name')
    profile.age = data.get('age')
    profile.gender = data.get('gender')
    profile.height = data.get('height')
    profile.weight = data.get('weight')
    profile.fitness_level = data.get('fitness_level')
    profile.goals = data.get('goals')
    profile.available_equipment = data.get('available_equipment')
    profile.health_conditions = data.get('health_conditions')
    profile.workout_frequency = data.get('workout_frequency')
    
    db.session.add(profile)
    db.session.commit()
    
    return jsonify(profile.to_dict()), 201

@user.route('/generate-plan', methods=['POST'])
def generate_plan():
    profile = UserProfile.query.first()
    if not profile:
        return jsonify({'error': 'No profile found. Please create a profile first.'}), 400
    
    try:
        plan = generate_workout_plan(profile)
        return jsonify({'plan': plan})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
