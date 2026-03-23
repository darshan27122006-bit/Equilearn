from flask import Blueprint, request, jsonify
from app.services.lesson_service import LessonService

lesson_bp = Blueprint('lesson', __name__)
lesson_service = LessonService()

@lesson_bp.route('/', methods=['GET'])
def get_lesson():
    topic = request.args.get('topic')
    language = request.args.get('language', 'english')
    level = request.args.get('level', 'standard')

    if not topic:
        return jsonify({"error": "Missing 'topic' query parameter"}), 400

    content = lesson_service.get_lesson(topic, language, level)

    if content is None:
        return jsonify({"error": f"Lesson on '{topic}' not found in demo dataset."}), 404

    # Normalize response values slightly to reflect what was actually retrieved
    actual_level = 'easy' if 'easy' in level or 'begin' in level else ('expert' if 'expert' in level or 'detail' in level or 'adv' in level else 'standard')

    return jsonify({
        "topic": topic,
        "language": language,
        "level": actual_level,
        "content": content,
        "source": "demo_dataset"
    }), 200
