import pytesseract
import pdfplumber
import docx
import cv2
import numpy as np
import os
import sys
from PIL import Image

# Configure tesseract path for Windows
tesseract_available = False
if sys.platform == "win32":
    # Try common Windows installation paths
    tesseract_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Users\deepa\AppData\Local\Programs\Tesseract-OCR\tesseract.exe",
        os.path.join(os.getenv('LOCALAPPDATA', ''), 'Programs', 'Tesseract-OCR', 'tesseract.exe')
    ]
    for t_path in tesseract_paths:
        if os.path.exists(t_path):
            pytesseract.pytesseract.tesseract_cmd = t_path
            tesseract_available = True
            break
    
    # Final check if it was found in PATH by pytesseract already
    if not tesseract_available:
        try:
            # Check if tesseract is in PATH
            import subprocess
            subprocess.run(['tesseract', '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            tesseract_available = True
        except:
            tesseract_available = False

class OCRService:
    def __init__(self):
        # Mapping of common language names/codes to Tesseract lang codes
        self.lang_map = {
            'en': 'eng',
            'hi': 'hin',
            'ta': 'tam',
            'te': 'tel',
            'kn': 'kan',
            'ml': 'mal',
            'bn': 'ben',
            'mr': 'mar',
            'gu': 'guj',
            'ur': 'urd',
            'pa': 'pan',
            'as': 'asm',
            'or': 'ori',
            # Minor languages might need additional packs
            'kok': 'kok',
            'mni': 'mni',
            'brx': 'brx',
            'ks': 'kas',
            'mai': 'mai'
        }

    def extract_text(self, file_path, file_type, language='en'):
        """
        Extract text from PDF, Image, or Docx with language support
        """
        try:
            if file_type == 'pdf':
                return self._extract_from_pdf(file_path)
            elif file_type in ['jpg', 'jpeg', 'png', 'image']:
                result = self.extract_text_from_image(file_path, language)
                if result.get("status") == "success":
                    return result.get("text")
                return '{"error": "OCR processing failed", "details": "' + result.get("message", "Check image quality") + '"}'
            elif file_type in ['doc', 'docx']:
                return self._extract_from_docx(file_path)
            else:
                return '{"error": "OCR processing failed", "details": "Unsupported file type"}'
        except Exception as e:
            print(f"Extraction Error: {e}")
            return '{"error": "OCR processing failed", "details": "Check image quality"}'

    def extract_text_from_image(self, image_path, language='en'):
        """Extract text from an image with advanced preprocessing"""
        try:
            # 1. Load image using OpenCV
            img = cv2.imread(image_path)
            if img is None:
                return {
                    "status": "error",
                    "message": "Could not read image for OCR"
                }

            # 2. Convert image to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 5. Resize small images if necessary (better OCR accuracy)
            height, width = gray.shape
            if height < 800 or width < 800:
                gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
                
            # 3. Remove noise using median blur to preserve edges
            # median blur works well for salt and pepper noise often found in scanned documents
            gray = cv2.medianBlur(gray, 3)
            
            # 4. Apply thresholding to increase contrast
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Save preprocessed image temporarily for pytesseract
            processed_path = image_path + ".processed.jpg"
            cv2.imwrite(processed_path, thresh)
            
            # Determine language code
            lang = self.lang_map.get(language, 'eng')
            
            # Extract text
            text = pytesseract.image_to_string(Image.open(processed_path), lang=lang, config='--psm 6')
            
            # Clean up temporary file
            if os.path.exists(processed_path):
                os.remove(processed_path)
                
            text = text.strip()
            
            if not text:
                return {
                    "status": "error",
                    "message": "No readable text detected"
                }
                
            return {
                "status": "success",
                "text": text
            }
        except Exception as e:
            print(f"OCR Error: {e}")
            
            if not tesseract_available:
                return {
                    "status": "error",
                    "message": "Tesseract OCR engine not found. Please install it or check path."
                }
            
            # Fallback without preprocessing just in case
            try:
                lang = self.lang_map.get(language, 'eng')
                text = pytesseract.image_to_string(Image.open(image_path), lang=lang, config='--psm 6').strip()
                if not text:
                    return {
                        "status": "error",
                        "message": "No readable text detected"
                    }
                return {
                    "status": "success",
                    "text": text
                }
            except Exception as inner_e:
                print(f"OCR Fallback Error: {inner_e}")
                return {
                    "status": "error",
                    "message": "OCR processing failed"
                }

    def _extract_from_pdf(self, pdf_path):
        """Use pdfplumber for high-quality text extraction from PDFs"""
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # If no text extracted (likely image-based PDF), fallback to OCR
            if not text.strip():
                return self._ocr_pdf_fallback(pdf_path)
                
            return text.strip()
        except Exception as e:
            print(f"PDF Extraction Error: {e}")
            return self._ocr_pdf_fallback(pdf_path)

    def _ocr_pdf_fallback(self, pdf_path):
        """Fallback to OCR if pdfplumber fails or PDF is image-based"""
        try:
            from pdf2image import convert_from_path
            pages = convert_from_path(pdf_path)
            text = ""
            for page in pages:
                text += pytesseract.image_to_string(page, lang='eng', config='--psm 6')
            return text.strip()
        except Exception as e:
            print(f"PDF OCR Fallback failed: {e}")
            return '{"error": "OCR processing failed", "details": "Check image quality"}'

    def _extract_from_docx(self, docx_path):
        try:
            doc = docx.Document(docx_path)
            text = []
            for para in doc.paragraphs:
                text.append(para.text)
            return '\n'.join(text).strip()
        except Exception as e:
            return f"Error reading DOCX: {e}"
