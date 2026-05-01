from flask import Flask, render_template, jsonify, request, session
from config import Config
from extensions import db
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
    app.config['SESSION_COOKIE_SECURE'] = False
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    
    db.init_app(app)
    
    with app.app_context():
        from models.muscle import Muscle
        from models.exercise import Exercise
        from models.user_profile import UserProfile
        from models.workout_log import WorkoutLog
        from models.community import (
            CommunityUser, Follow, Post, PostImage, Comment, 
            Like, CommentLike, Tag, PostTag, UserSession
        )
        db.create_all()
    
    from routes.main import main
    from routes.muscles import muscles
    from routes.user import user
    from routes.workout import workout
    from routes.analysis import analysis
    from routes.community import community
    
    app.register_blueprint(main)
    app.register_blueprint(muscles)
    app.register_blueprint(user)
    app.register_blueprint(workout)
    app.register_blueprint(analysis)
    app.register_blueprint(community)
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
