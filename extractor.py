import os
import pytesseract
from PIL import Image
import fitz  # PyMuPDF
from docx import Document


def extract_text(filepath: str) -> str:
    """Extract text from PDF, DOCX, image, or plain text/code file."""
    ext = os.path.splitext(filepath)[1].lower()

    if ext == '.pdf':
        return extract_from_pdf(filepath)
    elif ext in ('.docx', '.doc'):
        return extract_from_docx(filepath)
    elif ext in ('.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.webp'):
        return extract_from_image(filepath)
    elif ext in ('.txt', '.py', '.js', '.cpp', '.java', '.c', '.cs', '.ts', '.rb', '.go'):
        return extract_from_text(filepath)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def extract_from_pdf(filepath: str) -> str:
    """Extract text from PDF using PyMuPDF. Falls back to OCR if text-empty pages found."""
    doc = fitz.open(filepath)
    full_text = []
    for page in doc:
        text = page.get_text().strip()
        if text:
            full_text.append(text)
        else:
            # Scanned PDF page — use OCR
            pix = page.get_pixmap(dpi=200)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            ocr_text = pytesseract.image_to_string(img)
            full_text.append(ocr_text.strip())
    doc.close()
    return "\n".join(full_text)


def extract_from_docx(filepath: str) -> str:
    """Extract text from .docx Word documents."""
    doc = Document(filepath)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    # Also extract from tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    paragraphs.append(cell.text.strip())
    return "\n".join(paragraphs)


def extract_from_image(filepath: str) -> str:
    """Extract text from image using Tesseract OCR."""
    img = Image.open(filepath)
    # Enhance image for better OCR
    img = img.convert('L')  # Grayscale
    text = pytesseract.image_to_string(img, config='--psm 6')
    return text.strip()


def extract_from_text(filepath: str) -> str:
    """Read plain text or source code files."""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()
