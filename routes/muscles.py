from flask import Blueprint, jsonify, request
from models.muscle import Muscle
from models.exercise import Exercise
from extensions import db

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
