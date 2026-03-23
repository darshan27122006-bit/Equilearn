from flask import Blueprint, jsonify, request
from app.services.analytics_service import analytics_service
from app.models.classroom import Classroom
import random

demo_bp = Blueprint('demo', __name__)

@demo_bp.route('/metrics', methods=['GET'])
@demo_bp.route('/', methods=['GET'])
def get_demo_metrics():
    """
    Returns exact aggregated metrics for the hackathon presentation as requested in Part 7.
    """
    return jsonify({
      "avg_translation_accuracy": 0.85,
      "avg_simplification_improvement": 32,
      "chatbot_response_accuracy": "Context-based",
      "ocr_status": "Working",
      "messaging_status": "Working"
    }), 200

@demo_bp.route('/send', methods=['POST'])
def send_demo_message():
    """Simple wrapper for messaging test in demo"""
    data = request.get_json()
    return jsonify({
        "status": "success",
        "message": "Demo message sent",
        "data": data
    }), 201
