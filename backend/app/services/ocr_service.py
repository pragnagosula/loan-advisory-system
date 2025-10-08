# backend/app/services/ocr_service.py - PDF + Image Compatible Version

import pytesseract
from PIL import Image
import cv2
import numpy as np
import re
import logging
from typing import Dict
from pdf2image import convert_from_path
import os

logger = logging.getLogger(__name__)

# IMPORTANT: Set Tesseract path for Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Set Poppler path for Windows PDF conversion
POPPLER_PATH = r"C:\poppler\Release-25.07.0-0\poppler-25.07.0\Library\bin"

class DocumentOCR:
    def __init__(self):
        try:
            pytesseract.get_tesseract_version()
            logger.info("Tesseract OCR is available")
        except Exception as e:
            logger.error(f"Tesseract OCR not found: {str(e)}")

    def preprocess_image(self, img: np.ndarray) -> np.ndarray:
        """Enhanced image preprocessing for better OCR"""
        try:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
            thresh = cv2.adaptiveThreshold(
                denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            )
            kernel = np.ones((1, 1), np.uint8)
            processed = cv2.dilate(thresh, kernel, iterations=1)
            processed = cv2.erode(processed, kernel, iterations=1)
            # Optional: upscale for better OCR
            processed = cv2.resize(processed, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            return processed
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            return None

    def convert_pdf_to_images(self, pdf_path: str):
        """Convert PDF to list of PIL images"""
        try:
            pages = convert_from_path(pdf_path, dpi=300, poppler_path=POPPLER_PATH)
            return pages
        except Exception as e:
            logger.error(f"PDF conversion error: {str(e)}")
            return []

    def extract_text_from_file(self, file_path: str) -> str:
        """Extract text from image or PDF"""
        try:
            ext = os.path.splitext(file_path)[1].lower()
            text_all = ""

            if ext == ".pdf":
                pages = self.convert_pdf_to_images(file_path)
                for i, page in enumerate(pages):
                    img = np.array(page)
                    processed = self.preprocess_image(img)
                    text = pytesseract.image_to_string(processed, lang='eng') if processed is not None else ""
                    text_all += text + "\n"
            else:
                # Image file
                img = cv2.imread(file_path)
                processed = self.preprocess_image(img) if img is not None else None
                text_all = pytesseract.image_to_string(processed, lang='eng') if processed is not None else ""

            logger.info(f"OCR extracted text length: {len(text_all)}")
            logger.debug(f"OCR text preview: {text_all[:200]}")
            return text_all
        except Exception as e:
            logger.error(f"OCR extraction error: {str(e)}")
            return ""

    def extract_aadhar_info(self, file_path: str) -> Dict:
        """Extract Aadhar info from image or PDF"""
        try:
            text = self.extract_text_from_file(file_path)
            print("RAW OCR TEXT:", text[:500])

            if not text or len(text) < 10:
                return {'error': 'Could not extract text', 'extracted': False,
                        'aadhar_number': None, 'name': None, 'dob': None}

            # Aadhar number
            aadhar_number = None
            for pattern in [r'\b(\d{4}\s?\d{4}\s?\d{4})\b', r'\b(\d{12})\b']:
                match = re.search(pattern, text)
                if match:
                    aadhar_number = match.group(1)
                    break

            # DOB
            dob = None
            for pattern in [r'\b(\d{2}[/-]\d{2}[/-]\d{4})\b', r'\b(\d{2}\s+\d{2}\s+\d{4})\b',
                            r'(?:DOB|D\.O\.B|Birth)\s*:?\s*(\d{2}[/-]\d{2}[/-]\d{4})']:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    dob = match.group(1)
                    break

            # Name
            name = None
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                if len(line) > 3 and line.isupper() and 2 <= len(line.split()) <= 4 and not any(c.isdigit() for c in line):
                    name = line
                    break
            if not name:
                name_match = re.search(r'([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)', text)
                if name_match:
                    name = name_match.group(1)

            return {'aadhar_number': aadhar_number, 'name': name, 'dob': dob, 'extracted': True,
                    'raw_text_preview': text[:200]}

        except Exception as e:
            logger.error(f"Aadhar OCR error: {str(e)}")
            return {'error': str(e), 'extracted': False,
                    'aadhar_number': None, 'name': None, 'dob': None}

    def extract_pan_info(self, file_path: str) -> Dict:
        """Extract PAN info from image or PDF"""
        try:
            text = self.extract_text_from_file(file_path)
            print("RAW OCR TEXT:", text[:500])

            if not text or len(text) < 10:
                return {'error': 'Could not extract text', 'extracted': False,
                        'pan_number': None, 'name': None}

            # PAN number
            pan_number = None
            for pattern in [r'\b([A-Z]{5}\d{4}[A-Z]{1})\b', r'([A-Z]{3}[PCHABGJLFT]{1}[A-Z]{1}\d{4}[A-Z]{1})']:
                match = re.search(pattern, text)
                if match:
                    pan_number = match.group(1)
                    break

            # Name
            name = None
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                if len(line) > 3 and line.isupper() and 2 <= len(line.split()) <= 4 and not any(c.isdigit() for c in line):
                    name = line
                    break
            if not name:
                name_match = re.search(r'(?:Name|NAME)\s*:?\s*([A-Z\s]+)', text)
                if name_match:
                    name = name_match.group(1).strip()

            return {'pan_number': pan_number, 'name': name, 'extracted': True, 'raw_text_preview': text[:200]}

        except Exception as e:
            logger.error(f"PAN OCR error: {str(e)}")
            return {'error': str(e), 'extracted': False,
                    'pan_number': None, 'name': None}


# Dummy fallback for testing without Tesseract
class DummyDocumentOCR:
    def extract_aadhar_info(self, file_path: str) -> Dict:
        logger.warning("Using dummy Aadhar extraction")
        return {'aadhar_number': '1234 5678 9012', 'name': 'TEST USER', 'dob': '01/01/1990', 'extracted': True}

    def extract_pan_info(self, file_path: str) -> Dict:
        logger.warning("Using dummy PAN extraction")
        return {'pan_number': 'ABCDE1234F', 'name': 'TEST USER', 'extracted': True}


# Auto-select OCR
try:
    pytesseract.get_tesseract_version()
    logger.info("Using real OCR service")
except:
    logger.warning("Tesseract not found, using dummy OCR")
    DocumentOCR = DummyDocumentOCR
