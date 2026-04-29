from extensions import db

class Muscle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    english_name = db.Column(db.String(100), nullable=True)
    group = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)
    image_coords = db.Column(db.String(200), nullable=True)
    exercises = db.relationship('Exercise', backref='muscle', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'english_name': self.english_name,
            'group': self.group,
            'description': self.description,
            'image_coords': self.image_coords
        }
