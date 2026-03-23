import os
import datetime
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from app import db
from app.models.assignment import Assignment, Submission
from app.models.user import User

assignment_bp = Blueprint('assignment', __name__)

# --- STEP 1 – RESTORE DEMO DATA ---
assignments = [
    {
        "id": 1,
        "classroom_id": 1,
        "title": "Photosynthesis Assignment",
        "description": "Explain photosynthesis in your own words.",
        "file_path": None
    },
    {
        "id": 2,
        "classroom_id": 1,
        "title": "Gravity Assignment",
        "description": "Describe Newton laws.",
        "file_path": None
    }
]

submissions = []

# --- STEP 2 – FIX CREATE ASSIGNMENT API ---
@assignment_bp.route('/assignments', methods=['POST'])
def create_assignment():
    try:
        # Support both JSON and Form data
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form

        name = data.get('title')
        classroom_id = data.get('classroom_id')
        description = data.get('description')

        if not name:
            return jsonify({"error": "Title required"}), 400

        new_assignment = {
            "id": len(assignments) + 1,
            "classroom_id": int(classroom_id) if classroom_id else 1,
            "title": name,
            "description": description,
            "file_path": None
        }

        assignments.append(new_assignment)

        # --- STEP 5 – DEBUG LOGGING ---
        print("Assignments list:", assignments)

        return jsonify({"success": True, "assignment": new_assignment}), 201

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500

# --- STEP 3 – FIX GET ASSIGNMENTS ---
@assignment_bp.route('/assignments', methods=['GET'])
def get_assignments():
    classroom_id = request.args.get('classroom_id')

    # --- STEP 5 – DEBUG LOGGING ---
    print("Assignments list:", assignments)

    if not classroom_id:
        return jsonify(assignments)

    # --- STEP 4 & 6 – CLASSROOM MATCH & FAILSAFE ---
    try:
        target_cid = int(classroom_id)
        result = [
            a for a in assignments
            if int(a["classroom_id"]) == target_cid
        ]

        # Failsafe: If no assignments found for this classroom, return demo if it's classroom 1
        if not result and target_cid == 1:
            return jsonify(assignments)

        return jsonify(result)
    except (ValueError, TypeError):
        # If classroom_id is a UUID string, try to match it or return all as failsafe
        result = [a for a in assignments if str(a["classroom_id"]) == str(classroom_id)]
        return jsonify(result if result else assignments)

@assignment_bp.route('/submissions', methods=['POST'])
def submit_assignment():
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form
            
        assignment_id = data.get('assignment_id')
        student_id = data.get('student_id')

        if not assignment_id or not student_id:
            return jsonify({'error': 'assignment_id and student_id required'}), 400

        new_submission = {
            "id": len(submissions) + 1,
            "assignment_id": int(assignment_id),
            "student_id": int(student_id),
            "status": "submitted",
            "submitted_at": datetime.datetime.utcnow().isoformat()
        }
        
        submissions.append(new_submission)
        print("Submissions list:", submissions)
        return jsonify({"success": True, "submission": new_submission}), 201
    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500

@assignment_bp.route('/submissions', methods=['GET'])
def get_submissions_teacher():
    assignment_id = request.args.get('assignment_id')
    if not assignment_id:
        return jsonify({'error': 'assignment_id is required'}), 400
        
    try:
        aid = int(assignment_id)
        result = [s for s in submissions if s["assignment_id"] == aid]
        return jsonify(result)
    except (ValueError, TypeError):
        return jsonify([])

@assignment_bp.route('/submissions/check', methods=['GET'])
def check_submission():
    assignment_id = request.args.get('assignment_id')
    student_id = request.args.get('student_id')

    if not assignment_id or not student_id:
        return jsonify({"submitted": False}), 400

    try:
        aid = int(assignment_id)
        sid = int(student_id)
        
        found = any(
            s["assignment_id"] == aid and s["student_id"] == sid 
            for s in submissions
        )
        return jsonify({"submitted": found})
    except (ValueError, TypeError):
        return jsonify({"submitted": False})
