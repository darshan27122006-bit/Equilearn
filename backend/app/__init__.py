
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from pymongo import MongoClient

db = SQLAlchemy()
jwt = JWTManager()
mongo = None # Global mongo client placeholder

def create_app(config_name='development'):
    global mongo
    app = Flask(__name__)
    
    # Load configuration
    if config_name == 'development':
        from app.config import DevelopmentConfig
        app.config.from_object(DevelopmentConfig)
    elif config_name == 'production':
        from app.config import ProductionConfig
        app.config.from_object(ProductionConfig)
    else:
        from app.config import Config
        app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    
    # MongoDB Initialization
    app.mongo = None
    try:
        # Use a short timeout for the ping to avoid hanging on startup
        mongo_client = MongoClient(app.config['MONGO_URI'], serverSelectionTimeoutMS=2000)
        # Test connection
        mongo_client.admin.command('ping')
        app.mongo = mongo_client
        mongo = mongo_client
        app.logger.info("MongoDB connection established successfully.")
    except Exception as e:
        app.logger.warning(f"Note: MongoDB connection could not be established: {e}")
        app.logger.warning("The application will continue to run, but features requiring MongoDB may be limited.")
        app.mongo = None
    # Enable CORS for all routes (simplify for dev)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Register Blueprints 
    from app.routes.auth_routes import auth_bp
    from app.routes.classroom_routes import classroom_bp
    from app.routes.content_routes import content_bp
    from app.routes.assignment_routes import assignment_bp
    from app.routes.doubt_routes import doubt_bp
    from app.routes.assessment_routes import assessment_bp
    from app.routes.dm_routes import dm_bp
    
    from app.routes.ai_routes import ai_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.teacher_routes import teacher_bp
    from app.routes.student_routes import student_bp
    from app.routes.debug_routes import debug_bp
    from app.routes.validation_routes import validation_bp
    from app.routes.demo_routes import demo_bp
    from app.routes.lesson_routes import lesson_bp
    from app.routes.ocr_routes import ocr_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(classroom_bp, url_prefix='/api/classrooms')
    app.register_blueprint(content_bp, url_prefix='/api/content')
    app.register_blueprint(assignment_bp, url_prefix='/api')
    app.register_blueprint(doubt_bp, url_prefix='/api/doubts')
    app.register_blueprint(assessment_bp, url_prefix='/api/assessment')
    app.register_blueprint(dm_bp, url_prefix='/api/dm')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(teacher_bp, url_prefix='/api/teacher')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(debug_bp, url_prefix='/api/debug')
    app.register_blueprint(validation_bp, url_prefix='/api/validation')
    app.register_blueprint(demo_bp, url_prefix='/api/demo')
    app.register_blueprint(lesson_bp, url_prefix='/api/lesson')
    app.register_blueprint(ocr_bp, url_prefix='/api/ocr')

    # Import models for DB creation
    from app.models import user, classroom, content, assignment, doubt, dm, progress 

    # Static route to serve uploads and audio
    from flask import send_from_directory
    @app.route('/uploads/<path:filename>')
    def serve_uploads(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    @app.route('/media/audio/<path:filename>')
    def serve_audio(filename):
        # Aligned with the Issue 1 requirement
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    return app
