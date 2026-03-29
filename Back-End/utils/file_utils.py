import os
from pathlib import Path

# ──────────────────────────────────────────────
# Main dispatcher — call this for any uploaded file
# ──────────────────────────────────────────────
def extract_text(file_path: str) -> dict:
    """
    Detect file type and extract text accordingly.

    Returns:
        {
            "text":      str,         # extracted plain text
            "file_type": str,         # e.g. "pdf", "docx", "txt"
            "word_count": int,
            "error":     str | None,
        }
    """
    suffix = Path(file_path).suffix.lower().lstrip(".")
    
    # Check if the file exceeds 100MB (100 * 1024 * 1024 bytes)
    try:
        if os.path.getsize(file_path) > 100 * 1024 * 1024:
            return {
                "text": "",
                "file_type": suffix,
                "word_count": 0,
                "error": "File extraction failed: File exceeds the 100MB memory limit.",
            }
    except Exception as e:
        return {
            "text": "",
            "file_type": suffix,
            "word_count": 0,
            "error": str(e),
        }

    handlers = {
        "pdf":  _extract_pdf,
        "docx": _extract_docx,
        "doc":  _extract_docx,
        "txt":  _extract_txt,
        "md":   _extract_txt,
        "csv":  _extract_txt,
        "json": _extract_txt,
        "html": _extract_html,
        "htm":  _extract_html,
    }

    handler = handlers.get(suffix, _extract_unknown)
    try:
        text = handler(file_path)
        return {
            "text":       text,
            "file_type":  suffix,
            "word_count": len(text.split()),
            "error":      None,
        }
    except Exception as e:
        return {
            "text":       "",
            "file_type":  suffix,
            "word_count": 0,
            "error":      str(e),
        }


# ──────────────────────────────────────────────
# Individual handlers
# ──────────────────────────────────────────────
def _extract_pdf(path: str) -> str:
    from ocr_utils import extract_pdf_text
    return extract_pdf_text(path)


def _extract_docx(path: str) -> str:
    from docx import Document
    doc = Document(path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    # Also extract tables
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                paragraphs.append(row_text)
    return "\n\n".join(paragraphs)


def _extract_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _extract_html(path: str) -> str:
    """Strip HTML tags and return plain text."""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        raw = f.read()
    try:
        # Use regex fallback — no extra dependency needed
        import re
        text = re.sub(r"<style[^>]*>.*?</style>", "", raw, flags=re.DOTALL)
        text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.DOTALL)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()
    except Exception:
        return raw


def _extract_unknown(path: str) -> str:
    """Last resort: try reading as UTF-8 text."""
    try:
        return _extract_txt(path)
    except Exception:
        return f"[Cannot extract text from this file type: {Path(path).suffix}]"


# ──────────────────────────────────────────────
# File type detection helpers
# ──────────────────────────────────────────────
IMAGE_EXTENSIONS  = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff"}
VIDEO_EXTENSIONS  = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".flv", ".wmv"}
AUDIO_EXTENSIONS  = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".wma"}
DOC_EXTENSIONS    = {".pdf", ".docx", ".doc", ".txt", ".md", ".csv", ".json", ".html", ".htm"}


def get_media_type(file_path: str) -> str:
    """
    Returns one of: 'image' | 'video' | 'audio' | 'document' | 'unknown'
    """
    ext = Path(file_path).suffix.lower()
    if ext in IMAGE_EXTENSIONS:
        return "image"
    if ext in VIDEO_EXTENSIONS:
        return "video"
    if ext in AUDIO_EXTENSIONS:
        return "audio"
    if ext in DOC_EXTENSIONS:
        return "document"
    return "unknown"


def is_allowed_file(filename: str) -> bool:
    allowed = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS | AUDIO_EXTENSIONS | DOC_EXTENSIONS
    return Path(filename).suffix.lower() in allowed


def safe_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal."""
    from werkzeug.utils import secure_filename
    return secure_filename(filename)
