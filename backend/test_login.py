
import requests
import time

BASE_URL = "http://127.0.0.1:5000/api"

print("Attempting login...")
try:
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": "teacher@mlassistant.com",
        "password": "teacher123"
    }, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Body: {response.text}")
except Exception as e:
    print(f"Error: {e}")
