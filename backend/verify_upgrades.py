import sys
import os

# Add the directory containing this script to the path
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.append(script_dir)

from app import create_app, db

def test_endpoints():
    print("Initializing Flask app for testing...")
    app = create_app('testing')
    
    with app.test_client() as client:
        with app.app_context():
            # Test Part 1 & 2: Validation
            print("\n--- Testing Validation Endpoints ---")
            
            # 1. validate_translation
            payload_trans = {
                "original_text": "Photosynthesis is the process by which green plants make their food.",
                "translated_text": "प्रकाश संश्लेषण वह प्रक्रिया है जिसके द्वारा हरे पौधे अपना भोजन बनाते हैं।",
                "target_language": "hi"
            }
            res_trans = client.post('/api/validation/validate_translation', json=payload_trans)
            print(f"Translation Validation [{res_trans.status_code}]:", res_trans.json)
            
            # 2. validate_simplification
            payload_simp = {
                "original_text": "Photosynthesis is a complex biochemical process where chlorophyll absorbs photons, initiating an electron transport chain.",
                "simplified_text": "Photosynthesis is how plants use sunlight to make food. Specialized plant cells catch the light to start this process."
            }
            res_simp = client.post('/api/validation/validate_simplification', json=payload_simp)
            print(f"Simplification Validation [{res_simp.status_code}]:", res_simp.json)
            
            # Test Part 7: Demo Metrics
            print("\n--- Testing Demo Metrics Endpoint ---")
            res_demo = client.get('/api/demo/metrics')
            print(f"Demo Metrics [{res_demo.status_code}]:", res_demo.json)

if __name__ == '__main__':
    test_endpoints()
