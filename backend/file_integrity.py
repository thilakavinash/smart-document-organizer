# backend/file_integrity.py
import os
from PyPDF2 import PdfReader
from PIL import Image

def is_pdf(path: str) -> bool:
    return path.lower().endswith('.pdf')

def pdf_is_encrypted(path: str) -> bool:
    try:
        reader = PdfReader(path)
        return reader.is_encrypted
    except Exception:
        return False

def file_is_corrupt(path: str) -> bool:
    try:
        if os.path.getsize(path) == 0:
            return True
        if path.lower().endswith('.pdf'):
            PdfReader(path)
        else:
            img = Image.open(path)
            img.verify()
        return False
    except Exception:
        return True