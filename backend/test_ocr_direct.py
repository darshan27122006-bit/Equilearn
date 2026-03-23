import sys
import os
import cv2
from PIL import Image
import pytesseract

try:
    print('Testing OCR explicitly...')
    # Setup Windows path
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    
    img = cv2.imread('test_ocr_image.png')
    if img is None:
        print('Could not read image')
        sys.exit(1)
        
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape
    if height < 800 or width < 800:
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    gray = cv2.medianBlur(gray, 3)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imwrite('processed.jpg', thresh)
    
    text = pytesseract.image_to_string(Image.open('processed.jpg'), lang='eng', config='--psm 6')
    print('Extracted:', text)
except Exception as e:
    print('Error:', str(e))
