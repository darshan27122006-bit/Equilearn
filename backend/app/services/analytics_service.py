import logging
from app import db
from app.models.progress import Progress
from app.models.classroom import Classroom
from app.models.user import User
from app.models.quiz import Quiz, StudentQuizAttempt

logger = logging.getLogger("AnalyticsService")

class AnalyticsService:
    def __init__(self):
        logger.info("Initializing AnalyticsService...")

    def get_classroom_analytics(self, classroom_id):
        """
        Calculates analytics including student engagement rate, 
        topic difficulty heatmap, and quiz performance trends.
        """
        try:
            classroom = Classroom.query.get(classroom_id)
            if not classroom:
                return None

            students = classroom.students.all()
            if not students:
                return {
                    "student_engagement_rate": 0,
                    "topic_difficulty": {},
                    "quiz_trends": []
                }
            
            student_ids = [student.id for student in students]
            
            # Engagement Rate (percentage of students with any progress > 0)
            engaged_students_count = 0
            for uid in student_ids:
                has_progress = Progress.query.filter_by(student_id=uid).filter(Progress.completion > 0).first()
                if has_progress:
                    engaged_students_count += 1
            
            engagement_rate = (engaged_students_count / len(students)) * 100

            # Topic Difficulty Heatmap (Lower score / lower completion = higher difficulty)
            # We aggregate by topic
            topic_difficulty = {}
            all_progress = Progress.query.filter(Progress.student_id.in_(student_ids)).all()
            
            topic_stats = {}
            for p in all_progress:
                if p.topic not in topic_stats:
                    topic_stats[p.topic] = {'total_score': 0, 'count': 0}
                topic_stats[p.topic]['total_score'] += p.score if p.score is not None else 0
                topic_stats[p.topic]['count'] += 1

            for topic, stats in topic_stats.items():
                avg_score = stats['total_score'] / stats['count'] if stats['count'] > 0 else 0
                # Difficulty: 100 - avg_score (e.g., if avg score is 90, difficulty is 10. If avg score is 40, difficulty is 60)
                topic_difficulty[topic] = max(0, 100 - avg_score)

            # Quiz Performance Trends
            # Fetch quiz attempts for the students in this classroom
            quiz_trends = []
            attempts = StudentQuizAttempt.query.filter(StudentQuizAttempt.student_id.in_(student_ids)).order_by(StudentQuizAttempt.completed_at.asc()).all()
            
            # Group by quiz_id or just chronologically
            # For simplicity, let's group by Quiz ID
            quiz_scores = {}
            for attempt in attempts:
                if attempt.quiz_id not in quiz_scores:
                    quiz_scores[attempt.quiz_id] = []
                quiz_scores[attempt.quiz_id].append(attempt.score)

            for qid, scores in quiz_scores.items():
                quiz = Quiz.query.get(qid)
                if quiz and quiz.content.classroom_id == classroom_id:
                    avg = sum(scores) / len(scores)
                    quiz_trends.append({
                        "quiz_title": quiz.title,
                        "average_score": round(avg, 2),
                        "attempts_count": len(scores)
                    })

            return {
                "student_engagement_rate": round(engagement_rate, 2),
                "topic_difficulty_heatmap": topic_difficulty,
                "quiz_performance_trends": quiz_trends
            }

        except Exception as e:
            logger.error(f"Failed to generate analytics for classroom {classroom_id}: {e}")
            return None

analytics_service = AnalyticsService()
