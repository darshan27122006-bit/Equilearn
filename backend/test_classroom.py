import os
import sys

# Add the current directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models.classroom import Classroom, ClassroomStudent
from app.models.assignment import Assignment, Submission

app = create_app('testing')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
app.config['TESTING'] = True

with app.app_context():
    try:
        db.create_all()
        print("Successfully created all tables!")
        print("Classroom and Assignment models are valid.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
