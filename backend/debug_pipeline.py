import transformers
import sys
import os

# Mock the pipeline function to log task names
original_pipeline = transformers.pipeline
def mocked_pipeline(task, *args, **kwargs):
    print(f"DEBUG: Pipeline called for task: {task}")
    return original_pipeline(task, *args, **kwargs)
transformers.pipeline = mocked_pipeline

# Add backend to path and try to create app
# Add the directory containing this script to the path
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.append(script_dir)
try:
    from app import create_app
    print("Attempting to create app...")
    app = create_app('testing')
    print("App created successfully!")
except Exception as e:
    print(f"ERROR DURING APP CREATION: {e}")
    import traceback
    traceback.print_exc()
