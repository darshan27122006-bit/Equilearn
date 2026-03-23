import os
import sys

# Add the current directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app

try:
    app = create_app('testing')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    print("App initialized successfully with all blueprints!")
except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
