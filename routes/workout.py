from flask import Blueprint, jsonify, request
from models.workout_log import WorkoutLog
from extensions import db
from datetime import datetime

workout = Blueprint('workout', __name__, url_prefix='/api/workout')

@workout.route('/logs', methods=['GET'])
def get_logs():
    logs = WorkoutLog.query.order_by(WorkoutLog.date.desc()).all()
    return jsonify([log.to_dict() for log in logs])

@workout.route('/logs/<int:log_id>', methods=['GET'])
def get_log(log_id):
    log = WorkoutLog.query.get_or_404(log_id)
    return jsonify(log.to_dict())

@workout.route('/logs/date/<date_str>', methods=['GET'])
def get_log_by_date(date_str):
    try:
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
        log = WorkoutLog.query.filter_by(date=date).first()
        if log:
            return jsonify(log.to_dict())
        return jsonify({'message': 'No log found for this date'}), 404
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

@workout.route('/logs', methods=['POST'])
def create_log():
    data = request.get_json()
    
    date_str = data.get('date')
    if date_str:
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
    else:
        date = datetime.utcnow().date()
    
    existing_log = WorkoutLog.query.filter_by(date=date).first()
    if existing_log:
        return jsonify({'error': 'Log for this date already exists'}), 400
    
    log = WorkoutLog(
        date=date,
        workout_plan=data.get('workout_plan', ''),
        exercises_completed=data.get('exercises_completed'),
        duration_minutes=data.get('duration_minutes'),
        calories_burned=data.get('calories_burned'),
        notes=data.get('notes')
    )
    
    db.session.add(log)
    db.session.commit()
    
    return jsonify(log.to_dict()), 201

@workout.route('/logs/<int:log_id>', methods=['PUT'])
def update_log(log_id):
    log = WorkoutLog.query.get_or_404(log_id)
    data = request.get_json()
    
    if 'workout_plan' in data:
        log.workout_plan = data['workout_plan']
    if 'exercises_completed' in data:
        log.exercises_completed = data['exercises_completed']
    if 'duration_minutes' in data:
        log.duration_minutes = data['duration_minutes']
    if 'calories_burned' in data:
        log.calories_burned = data['calories_burned']
    if 'notes' in data:
        log.notes = data['notes']
    
    db.session.commit()
    
    return jsonify(log.to_dict())

@workout.route('/logs/<int:log_id>', methods=['DELETE'])
def delete_log(log_id):
    log = WorkoutLog.query.get_or_404(log_id)
    
    db.session.delete(log)
    db.session.commit()
    
    return jsonify({'message': 'Log deleted successfully'})
