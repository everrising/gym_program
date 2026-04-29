from extensions import db

class Exercise(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    english_name = db.Column(db.String(200), nullable=True)
    muscle_id = db.Column(db.Integer, db.ForeignKey('muscle.id'), nullable=False)
    equipment = db.Column(db.String(200), nullable=True)
    difficulty = db.Column(db.String(20), nullable=True)
    description = db.Column(db.Text, nullable=True)
    steps = db.Column(db.Text, nullable=True)
    tips = db.Column(db.Text, nullable=True)
    video_url = db.Column(db.String(500), nullable=True)
    source_url = db.Column(db.String(500), nullable=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'english_name': self.english_name,
            'muscle_id': self.muscle_id,
            'equipment': self.equipment,
            'difficulty': self.difficulty,
            'description': self.description,
            'steps': self.steps,
            'tips': self.tips,
            'video_url': self.video_url,
            'source_url': self.source_url
        }
