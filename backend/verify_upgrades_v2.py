import sys
import os

# Add the directory containing this script to the path
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.append(script_dir)

from app import create_app, db
from app.services.chatbot_service import ChatbotService

def test_endpoints():
    print("Initializing Flask app for test verification...")
    app = create_app('testing')
    
    with app.test_client() as client:
        with app.app_context():
            print("\n--- Testing Part 1: Validation Simplification Metrics ---")
            payload_simp = {
                "original_text": "Photosynthesis is a complex biochemical process where chlorophyll absorbs photons, initiating an electron transport chain.",
                "simplified_text": "Photosynthesis is how plants use sunlight to make food. Specialized plant cells catch the light to start this process."
            }
            res_simp = client.post('/api/validation/validate_simplification', json=payload_simp)
            print(f"[{res_simp.status_code}]:", res_simp.json)
            
            print("\n--- Testing Part 3: Messages ---")
            res_msg = client.post('/api/demo/send', json={"sender_id": "test", "receiver_id": "test2"})
            print(f"POST Messages (from dm_routes testing wrapper) [{res_msg.status_code}]")
            
            print("\n--- Testing Part 5: Chatbot Constraint ---")
            bad_q = "What is the capital of France?"
            good_q = "What is gravity?"
            
            chatbot_service = ChatbotService()
            
            bad_res = chatbot_service.get_response(bad_q, "", level='easy')
            print(f"Chatbot Out-of-Context ({bad_q}): {bad_res}")
            
            good_res = chatbot_service.get_response(good_q, "", level='easy')
            print(f"Chatbot In-Context ({good_q}): {good_res}")
            
            print("\n--- Testing Part 7: Demo Metrics Endpoint ---")
            res_demo = client.get('/api/demo/metrics')
            print(f"Demo Metrics [{res_demo.status_code}]:", res_demo.json)

if __name__ == '__main__':
    test_endpoints()
