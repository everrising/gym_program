from flask import Blueprint, jsonify, request
from models.muscle import Muscle
from models.exercise import Exercise
from models.user_profile import UserProfile
from extensions import db
from services.ai_service import batch_evaluate_exercises, evaluate_exercise_difficulty

muscles = Blueprint('muscles', __name__, url_prefix='/api/muscles')

@muscles.route('/')
def get_muscles():
    muscle_list = Muscle.query.all()
    return jsonify([muscle.to_dict() for muscle in muscle_list])

@muscles.route('/<int:muscle_id>')
def get_muscle(muscle_id):
    muscle = Muscle.query.get_or_404(muscle_id)
    exercises = Exercise.query.filter_by(muscle_id=muscle_id).all()
    
    result = muscle.to_dict()
    result['exercises'] = [exercise.to_dict() for exercise in exercises]
    
    return jsonify(result)

@muscles.route('/group/<group_name>')
def get_muscles_by_group(group_name):
    muscle_list = Muscle.query.filter_by(group=group_name).all()
    return jsonify([muscle.to_dict() for muscle in muscle_list])

@muscles.route('/<int:muscle_id>/evaluations')
def get_muscle_exercises_evaluations(muscle_id):
    muscle = Muscle.query.get_or_404(muscle_id)
    exercises = Exercise.query.filter_by(muscle_id=muscle_id).all()
    user_profile = UserProfile.query.first()
    
    if not user_profile:
        return jsonify({
            'error': 'No user profile found. Please create a profile first to get personalized evaluations.',
            'message': '请先填写个人身体档案，以便获取个性化的动作评估。'
        }), 400
    
    try:
        evaluations = batch_evaluate_exercises(user_profile, exercises)
        return jsonify({
            'muscle_id': muscle_id,
            'muscle_name': muscle.name,
            'evaluations': evaluations
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '评估过程中出现错误，请重试。'
        }), 500

@muscles.route('/exercise/<int:exercise_id>/evaluation')
def get_exercise_evaluation(exercise_id):
    exercise = Exercise.query.get_or_404(exercise_id)
    user_profile = UserProfile.query.first()
    
    if not user_profile:
        return jsonify({
            'error': 'No user profile found. Please create a profile first to get personalized evaluations.',
            'message': '请先填写个人身体档案，以便获取个性化的动作评估。'
        }), 400
    
    try:
        evaluation = evaluate_exercise_difficulty(user_profile, exercise)
        return jsonify({
            'exercise_id': exercise_id,
            'exercise_name': exercise.name,
            **evaluation
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '评估过程中出现错误，请重试。'
        }), 500
