import io
import os
from pathlib import Path

from PIL import Image


# ──────────────────────────────────────────────
# Image OCR via Tesseract
# ──────────────────────────────────────────────
def ocr_image(image_path: str, lang: str = "eng") -> str:
    """
    Extract text from an image file using Tesseract OCR.
    Falls back to empty string on failure.
    """
    try:
        import pytesseract
        img = Image.open(image_path).convert("RGB")
        # Pre-process: upscale small images for better OCR accuracy
        w, h = img.size
        if w < 1000:
            scale = 1000 / w
            img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
        return pytesseract.image_to_string(img, lang=lang).strip()
    except Exception as e:
        return f"[OCR failed: {e}]"


def ocr_image_bytes(image_bytes: bytes, lang: str = "eng") -> str:
    """Extract text from raw image bytes."""
    try:
        import pytesseract
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        return pytesseract.image_to_string(img, lang=lang).strip()
    except Exception as e:
        return f"[OCR failed: {e}]"


# ──────────────────────────────────────────────
# PDF text extraction via PyMuPDF
# ──────────────────────────────────────────────
def extract_pdf_text(pdf_path: str) -> str:
    """
    Extract all text from a PDF.
    Uses PyMuPDF (fitz) for native text; falls back to per-page OCR
    for scanned/image-only PDFs.
    """
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(pdf_path)
        pages_text = []

        for page in doc:
            text = page.get_text("text").strip()

            if not text:
                # Scanned page — render and OCR
                pix = page.get_pixmap(dpi=200)
                img_bytes = pix.tobytes("png")
                text = ocr_image_bytes(img_bytes)

            pages_text.append(text)

        doc.close()
        return "\n\n".join(pages_text)
    except Exception as e:
        return f"[PDF extraction failed: {e}]"


def extract_pdf_page_count(pdf_path: str) -> int:
    """Return number of pages in a PDF."""
    try:
        import fitz
        doc = fitz.open(pdf_path)
        count = doc.page_count
        doc.close()
        return count
    except Exception:
        return 0
