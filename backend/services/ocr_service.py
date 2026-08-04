"""
services/ocr_service.py
-----------------------
This service has ONE responsibility: extract text from an image file.

Flow:
    image file  ->  Pillow (open image)  ->  pytesseract (OCR)  ->  plain text

It does NOT know anything about the database, authentication, or web requests.
Keeping it separate makes the code easier to read, test, and reuse.
"""

import pytesseract
from PIL import Image


class OCRException(Exception):
    """Raised when text extraction fails for a known, explainable reason."""

    pass


def check_tesseract_available():
    """
    Check whether the Tesseract OCR engine is installed on this machine.

    pytesseract is only a Python wrapper. The actual Tesseract program must be
    installed separately (see README). If it is missing we raise a clear error
    with installation instructions instead of letting the app crash.
    """
    try:
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        raise OCRException(
            "Tesseract OCR is not installed or not found on this system. "
            "Please install it to enable text extraction.\n"
            "  Windows: https://github.com/UB-Mannheim/tesseract/wiki\n"
            "  macOS:   brew install tesseract\n"
            "  Linux:   sudo apt install tesseract-ocr\n"
            "After installing, make sure 'tesseract' is on your system PATH."
        )


def extract_text(file_path):
    """
    Extract text from an image file located at `file_path`.

    Returns the extracted text as a string.
    Raises OCRException with a helpful message if something goes wrong.
    """
    # First make sure the OCR engine is actually available.
    check_tesseract_available()

    try:
        # Open the image using Pillow.
        with Image.open(file_path) as image:
            # Ask Tesseract to read the text from the image.
            text = pytesseract.image_to_string(image)
    except FileNotFoundError:
        raise OCRException("The uploaded file could not be found for processing.")
    except Exception as error:
        # Any other unexpected image/OCR error is wrapped in a clean message.
        raise OCRException(f"Failed to extract text from the document: {error}")

    # Return the text without leading/trailing blank space.
    return text.strip()
