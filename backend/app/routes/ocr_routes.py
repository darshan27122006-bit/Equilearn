import os
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from app.services.ocr_service import OCRService
import logging

logger = logging.getLogger("OCR_Routes")
ocr_bp = Blueprint('ocr', __name__)
ocr_service = OCRService()

@ocr_bp.route('', methods=['POST'])
def extract_text():
    if 'file' not in request.files:
        return jsonify({
            "status": "error",
            "message": "No file provided"
        }), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({
            "status": "error",
            "message": "No selected file"
        }), 400
        
    try:
        filename = secure_filename(file.filename)
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        
        # Save uploaded file temporarily
        file.save(file_path)
        
        # Run OCR service
        result = ocr_service.extract_text_from_image(file_path)
        
        # Delete temporary file
        if os.path.exists(file_path):
            os.remove(file_path)
            
        # Return exact result format required (status/text or status/message)
        if result.get('status') == 'success':
            return jsonify({
                "status": "success",
                "text": result.get("text")
            }), 200
        else:
            return jsonify({
                "status": "error",
                "message": result.get("message", "No readable text detected")
            }), 400
            
    except Exception as e:
        logger.error(f"OCR Endpoint Error: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
