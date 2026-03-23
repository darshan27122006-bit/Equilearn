import logging
from app import db
from app.models.progress import Progress
from app.models.content import Content

logger = logging.getLogger("PersonalizationService")

class PersonalizationService:
    def __init__(self):
        logger.info("Initializing PersonalizationService...")

    def get_student_level(self, student_id):
        """
        Calculates the student's learning level based on quiz accuracy (score)
        and topics completed.
        Returns: 'simple', 'standard', or 'detailed'
        """
        try:
            records = Progress.query.filter_by(student_id=student_id).all()
            if not records:
                return "standard"

            total_score = sum(r.score for r in records if r.score is not None)
            completed_topics = sum(1 for r in records if r.completion and r.completion >= 100)
            
            avg_score = total_score / len(records) if records else 0

            # Determine level
            if avg_score >= 80 and completed_topics > 0:
                return "detailed"
            elif avg_score < 50:
                return "simple"
            else:
                return "standard"

        except Exception as e:
            logger.error(f"Failed to determine student level: {e}")
            return "standard"

    def get_adaptive_content(self, student_id, content_id):
        """
        Returns the appropriate version of the content based on the student's level.
        """
        try:
            content = Content.query.filter_by(content_id=content_id).first()
            if not content:
                return None

            level = self.get_student_level(student_id)
            
            # Formulate the response based on level
            result = {
                "content_id": content.content_id,
                "topic": content.topic,
                "subject": content.subject,
                "assigned_level": level,
                "original_text": content.text,
            }

            if level == "simple":
                result["adaptive_text"] = content.simplified_text or content.text
                result["explanation"] = "This content has been simplified based on your previous performance to help you understand better."
            elif level == "detailed":
                # For detailed, we might want to provide the full text alongside additional resources.
                # In this demo, we can just return the original text with an encouraging message.
                result["adaptive_text"] = content.text
                result["explanation"] = "You're doing great! Here is the full detailed content for this topic."
            else:
                result["adaptive_text"] = content.text
                result["explanation"] = "Here is the standard content for this topic."

            return result

        except Exception as e:
            logger.error(f"Failed to get adaptive content: {e}")
            return None

personalization_service = PersonalizationService()
