import os
import io
from PIL import Image, ImageDraw, ImageFont

# Create a sample image with dummy text
img = Image.new('RGB', (400, 200), color = 'white')
d = ImageDraw.Draw(img)
# Using default font, text might be small
d.text((10,10), "Photosynthesis is the process by which plants make food using sunlight.", fill=(0,0,0))
test_image_path = "test_ocr_image.png"
img.save(test_image_path)

print(f"Created test image {test_image_path}")

# Use Flask test client to avoid needing requests library
import sys
sys.path.append('.')
from app import create_app

app = create_app()

try:
    with app.test_client() as client:
        with open(test_image_path, 'rb') as f:
            response = client.post(
                '/api/ocr', 
                data={'file': (f, test_image_path)}
            )
        print("Status Code:", response.status_code)
        print("Response JSON:", response.json)
except Exception as e:
    print("Test failed:", str(e))
finally:
    if os.path.exists(test_image_path):
        os.remove(test_image_path)

