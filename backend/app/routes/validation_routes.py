from flask import Blueprint, request, jsonify
import logging
from app.services.validation_service import ValidationService

validation_bp = Blueprint('validation', __name__)
logger = logging.getLogger("ValidationRoutes")
validation_service = ValidationService()

@validation_bp.route('/validate_translation', methods=['POST'])
def validate_translation():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No input data provided'}), 400

    original_text = data.get('original_text')
    translated_text = data.get('translated_text')
    target_language = data.get('target_language', 'en')

    if not original_text or not translated_text:
        return jsonify({'error': 'Missing original_text or translated_text'}), 400

    result = validation_service.validate_translation(original_text, translated_text, target_language)
    return jsonify(result), 200

@validation_bp.route('/validate_simplification', methods=['POST'])
def validate_simplification():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No input data provided'}), 400

    original_text = data.get('original_text')
    simplified_text = data.get('simplified_text')

    if not original_text or not simplified_text:
        return jsonify({'error': 'Missing original_text or simplified_text'}), 400

    result = validation_service.validate_simplification(original_text, simplified_text)
    return jsonify(result), 200
