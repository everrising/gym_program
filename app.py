from flask import Flask, render_template, jsonify, request
from config import Config
from extensions import db
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
    
    db.init_app(app)
    
    with app.app_context():
        from models.muscle import Muscle
        from models.exercise import Exercise
        from models.user_profile import UserProfile
        from models.workout_log import WorkoutLog
        db.create_all()
    
    from routes.main import main
    from routes.muscles import muscles
    from routes.user import user
    from routes.workout import workout
    from routes.analysis import analysis
    
    app.register_blueprint(main)
    app.register_blueprint(muscles)
    app.register_blueprint(user)
    app.register_blueprint(workout)
    app.register_blueprint(analysis)
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
