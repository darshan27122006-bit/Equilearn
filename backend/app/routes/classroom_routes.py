import logging
import uuid
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from app import db
from app.utils.auth_utils import get_user_id_from_header
from app.models.classroom import Classroom
from app.models.user import User

logger = logging.getLogger("ClassroomRoutes")
classroom_bp = Blueprint('classroom', __name__)

@classroom_bp.route('/', methods=['POST'])
@classroom_bp.route('', methods=['POST'])
def create_classroom():
    try:
        data = request.get_json()
        print("Received data:", data)

        name = data.get('name')
        teacher_id = data.get('teacher_id')

        if not name:
            return jsonify({"error": "Classroom name required"}), 400

        # Create persistent classroom
        new_classroom = Classroom(
            id=str(uuid.uuid4()),
            name=name,
            teacher_id=teacher_id,
            subject='General' # Default
        )
        db.session.add(new_classroom)
        
        # Also add teacher to teachers relationship if teacher_id exists
        if teacher_id:
            teacher = User.query.get(teacher_id)
            if teacher:
                new_classroom.teachers.append(teacher)
        
        db.session.commit()

        print("Classroom created:", new_classroom.id)

        return jsonify({
            "success": True,
            "classroom": new_classroom.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@classroom_bp.route('/', methods=['GET'])
@classroom_bp.route('', methods=['GET'])
def get_classrooms():
    # Return all classrooms from DB
    all_classrooms = Classroom.query.all()
    return jsonify([c.to_dict() for c in all_classrooms])

@classroom_bp.route('/join', methods=['POST'])
def join_classroom():
    try:
        user_id = get_user_id_from_header()
        user = User.query.get(user_id)
        
        if not user or user.role != 'student':
            return jsonify({'error': 'Only students can join classes'}), 403
            
        data = request.get_json()
        classroom_id = data.get('classroomId')
        
        classroom = Classroom.query.get(classroom_id)
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404
            
        if user in classroom.students:
             return jsonify({'success': True, 'message': 'Already joined'}), 200
             
        classroom.students.append(user)
        db.session.commit()
        
        logger.info(f"User {user_id} joined classroom {classroom_id}")
        return jsonify({'success': True, 'message': 'Joined successfully'})
    except Exception as e:
        logger.exception(f"Error joining classroom: {e}")
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

@classroom_bp.route('/<classroom_id>', methods=['GET'])
def get_classroom_details(classroom_id):
    try:
        classroom = Classroom.query.get(classroom_id)
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404

        # Security check: Is user part of this class?
        user_id = get_user_id_from_header()
        user = User.query.get(user_id)
        if user:
            if user.role == 'student' and user not in classroom.students:
                return jsonify({'error': 'Unauthorized, not a student in this class'}), 403
            if user.role == 'teacher' and user.id != classroom.teacher_id and user not in classroom.teachers:
                return jsonify({'error': 'Unauthorized, not a teacher of this class'}), 403
        
        return jsonify({
            'success': True, 
            'classroom': classroom.to_dict(),
            'students': [s.to_dict() for s in (classroom.students or [])]
        })
    except Exception as e:
        logger.exception(f"Error getting classroom details: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@classroom_bp.route('/<classroom_id>', methods=['DELETE'])
def delete_classroom(classroom_id):
    try:
        user_id = get_user_id_from_header()
        user = User.query.get(user_id)
        
        if not user or user.role not in ['admin', 'teacher']:
            return jsonify({'error': 'Unauthorized'}), 403
            
        classroom = Classroom.query.get(classroom_id)
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404
            
        if user.role == 'teacher' and user.id != classroom.teacher_id:
            return jsonify({'error': 'Not authorized to delete this classroom'}), 403
            
        db.session.delete(classroom)
        db.session.commit()
        
        logger.info(f"Classroom {classroom_id} deleted by {user_id}")
        return jsonify({'success': True, 'message': 'Classroom deleted successfully'})
    except Exception as e:
        logger.exception(f"Error deleting classroom: {e}")
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

@classroom_bp.route('/add-student', methods=['POST'])
def add_student():
    try:
        user_id = get_user_id_from_header()
        user = User.query.get(user_id)
        
        if not user or user.role not in ['admin', 'teacher']:
            return jsonify({'error': 'Unauthorized'}), 403
            
        data = request.get_json()
        classroom_id = data.get('classroomId')
        student_id = data.get('studentId')
        
        if not classroom_id or not student_id:
            return jsonify({'error': 'classroomId and studentId required'}), 400
            
        classroom = Classroom.query.get(classroom_id)
        student = User.query.get(student_id)
        
        if not classroom or not student:
            return jsonify({'error': 'Classroom or Student not found'}), 404
            
        if user.role == 'teacher' and user.id != classroom.teacher_id:
            return jsonify({'error': 'Not authorized to add students to this classroom'}), 403
            
        if student.role != 'student':
            return jsonify({'error': 'User is not a student'}), 400
            
        if student in classroom.students:
             return jsonify({'success': True, 'message': 'Student already added'}), 200
             
        classroom.students.append(student)
        db.session.commit()
        
        logger.info(f"Student {student_id} added to classroom {classroom_id} by {user_id}")
        return jsonify({'success': True, 'message': 'Student added successfully'})
    except Exception as e:
        logger.exception(f"Error adding student: {e}")
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500
