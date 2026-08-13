import os
import pytesseract
from PIL import Image

# Automatically check standard Windows installation paths for Tesseract
# in case it is not explicitly configured in the system PATH environment variable.
tesseract_windows_paths = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"
]

for path in tesseract_windows_paths:
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        break

def extract_text(uploaded_file) -> str:
    try:
        image = Image.open(uploaded_file)
        text = pytesseract.image_to_string(image)
        return text.strip()
    except Exception as e:
        raise Exception(f"Tesseract OCR Error: {str(e)}. Please check if Tesseract is installed and path is set.")
