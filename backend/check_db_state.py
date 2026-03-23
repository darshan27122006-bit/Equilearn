
import sys
import os

# Add the directory containing this script to the path
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.append(script_dir)

from app import create_app, db
from app.models.assignment import Assignment, Submission

app = create_app()
with app.app_context():
    asg = Assignment.query.all()
    sub = Submission.query.all()
    print(f"Assignments in DB: {len(asg)}")
    for a in asg:
        print(f"  Assignment ID: {a.id}, Classroom: {a.classroom_id}, Title: {a.title}")
    
    print(f"Submissions in DB: {len(sub)}")
    for s in sub:
        print(f"  Submission ID: {s.id}, Assignment ID: {s.assignment_id}, Student ID: {s.student_id}")

    # Check for direct matches
    if asg and sub:
        count = Submission.query.filter_by(assignment_id=asg[0].id).count()
        print(f"Submissions for FIRST assignment ({asg[0].id}): {count}")
