from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import random
from datetime import datetime

# Global variables declared at top
assessments = []
assessment_results = []

# Question bank
questions = [
 {
   "id":1,
   "question":"What is photosynthesis?",
   "options":["Food making process","Gravity","Water cycle","Energy"],
   "answer":"Food making process"
 },
 {
   "id":2,
   "question":"What is gravity?",
   "options":["Force of attraction","Light","Heat","Sound"],
   "answer":"Force of attraction"
 },
 {
   "id":3,
   "question":"What is ecosystem?",
   "options":["Living system","Machine","Device","Planet"],
   "answer":"Living system"
 }
]

assessment_bp = Blueprint('assessment', __name__)

@assessment_bp.route('/', methods=['GET'])
@jwt_required()
def get_assessment():
    try:
        # Return random questions
        num_to_return = min(len(questions), 5)
        selected_questions = random.sample(questions, num_to_return)
        
        # Remove answers before sending to client
        client_questions = []
        for q in selected_questions:
            client_questions.append({
                "id": q["id"],
                "question": q["question"],
                "options": q["options"]
            })
            
        return jsonify({
            "success": True,
            "questions": client_questions
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error fetching assessment: {str(e)}"
        }), 500

@assessment_bp.route('/submit', methods=['POST'])
@jwt_required()
def submit_assessment():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "Missing request data"}), 400
            
        student_id = data.get('student_id') or get_jwt_identity()
        user_answers = data.get('answers', [])
        
        if not isinstance(user_answers, list):
            return jsonify({"success": False, "message": "Invalid answer format"}), 400
            
        if not user_answers:
            return jsonify({"success": False, "message": "No answers provided"}), 400
            
        correct_count = 0
        total_count = len(user_answers)
        
        # Map questions for easy lookup
        question_map = {q['id']: q for q in questions}
        
        for ua in user_answers:
            if not isinstance(ua, dict):
                continue
            q_id = ua.get('question_id')
            user_ans = ua.get('answer')
            
            if q_id in question_map:
                if question_map[q_id]['answer'] == user_ans:
                    correct_count += 1
                    
        score = (correct_count / total_count * 100) if total_count > 0 else 0
        
        result = {
            "student_id": student_id,
            "score": score,
            "date": datetime.now().isoformat()
        }
        assessment_results.append(result)
        
        return jsonify({
            "success": True,
            "score": score,
            "message": "Assessment completed"
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error submitting assessment: {str(e)}"
        }), 500
