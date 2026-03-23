import traceback
import sys
import os

print(f"Python Executable: {sys.executable}")
print(f"Current Working Directory: {os.getcwd()}")
print(f"Python Path: {sys.path[:3]}") # Print first few entries

try:
    print("Attempting to import app.services.chatbot_service...")
    import app.services.chatbot_service
    print("Import successful!")
except Exception as e:
    print(f"IMPORT FAILED: {e}")
    with open('error_log.txt', 'w') as f:
        f.write(traceback.format_exc())
    print("Full traceback written to error_log.txt")
