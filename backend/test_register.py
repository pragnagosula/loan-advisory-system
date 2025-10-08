from pdf2image import convert_from_path
from app.services.ocr_service import DocumentOCR  # your OCR class
import os

# PDF path
pdf_path = "temp/Dummy_Aadhar_Card.pdf"  # use your PDF file path

# Convert PDF to images
try:
    pages = convert_from_path(pdf_path, dpi=300, poppler_path=r"C:\poppler\Release-25.07.0-0\poppler-25.07.0\Library\bin")
    print(f"Converted {len(pages)} pages to images.")
except Exception as e:
    print("PDF to image conversion failed:", e)
    exit()

# Save first page as image (for testing)
image_path = "temp/page1.png"
pages[0].save(image_path, "PNG")
print(f"Saved first page as {image_path}")

# Initialize OCR
ocr = DocumentOCR()

# Extract Aadhar info
aadhar_data = ocr.extract_aadhar_info(image_path)
print("Aadhar extraction result:", aadhar_data)

# Extract PAN info (if testing PAN PDF)
