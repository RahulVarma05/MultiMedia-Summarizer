"""
media_sum.py
Central orchestrator — receives a file path, detects type,
runs the appropriate pipeline, returns a summary string.

All heavy work is designed to run inside a Celery worker.
"""

import os
import tempfile
from pathlib import Path

from file_utils import get_media_type, extract_text
from summarizer import (
    summarize_text,
    summarize_image,
    summarize_long_text,
    summarize_video_content,
)


# ──────────────────────────────────────────────
# Main entry point
# ──────────────────────────────────────────────
def summarize_file(file_path: str, style: str = "concise",
                   progress_cb=None) -> dict:
    """
    Detect media type and route to the correct pipeline.

    progress_cb: optional callable(percent: int, message: str)
                 used to send real-time updates via SocketIO.

    Returns:
        {
            "summary":    str,
            "media_type": str,
            "metadata":   dict,
            "error":      str | None,
        }
    """
    media_type = get_media_type(file_path)
    _progress(progress_cb, 5, f"Detected media type: {media_type}")

    try:
        if media_type == "image":
            return _run_image(file_path, progress_cb)
        elif media_type == "video":
            return _run_video(file_path, progress_cb)
        elif media_type == "audio":
            return _run_audio(file_path, progress_cb)
        elif media_type == "document":
            return _run_document(file_path, style, progress_cb)
        else:
            return _error_result(media_type, "Unsupported file type")
    except Exception as e:
        return _error_result(media_type, str(e))


# ──────────────────────────────────────────────
# Image pipeline
# ──────────────────────────────────────────────
def _run_image(file_path: str, progress_cb) -> dict:
    _progress(progress_cb, 20, "Analyzing image...")
    summary = summarize_image(file_path)
    _progress(progress_cb, 100, "Done")
    return {"summary": summary, "media_type": "image", "metadata": {}, "error": None}


# ──────────────────────────────────────────────
# Video pipeline  (the fast approach)
# ──────────────────────────────────────────────
def _run_video(file_path: str, progress_cb) -> dict:
    from video_utils import extract_frames_and_audio_parallel, get_video_metadata
    from audio_utils import transcribe

    _progress(progress_cb, 10, "Reading video metadata...")
    metadata = get_video_metadata(file_path)

    _progress(progress_cb, 20, "Extracting key frames and audio in parallel...")
    frames_b64, audio_path = extract_frames_and_audio_parallel(file_path, max_frames=8)

    transcript = ""
    if audio_path and os.path.exists(audio_path):
        _progress(progress_cb, 50, "Transcribing audio with Whisper...")
        try:
            transcript = transcribe(audio_path)
        except Exception as e:
            transcript = f"[Transcription failed: {e}]"
        finally:
            _cleanup(audio_path)

    _progress(progress_cb, 75, f"Sending {len(frames_b64)} frames + transcript to Claude...")
    summary = summarize_video_content(transcript, frames_b64)

    _progress(progress_cb, 100, "Done")
    return {
        "summary":    summary,
        "media_type": "video",
        "metadata":   metadata,
        "error":      None,
    }


# ──────────────────────────────────────────────
# Audio pipeline
# ──────────────────────────────────────────────
def _run_audio(file_path: str, progress_cb) -> dict:
    from audio_utils import transcribe, get_audio_duration

    _progress(progress_cb, 20, "Transcribing audio with Whisper...")
    transcript = transcribe(file_path)

    _progress(progress_cb, 70, "Summarizing transcript...")
    summary = summarize_text(transcript, context="audio transcript")

    duration = get_audio_duration(file_path)
    _progress(progress_cb, 100, "Done")
    return {
        "summary":    summary,
        "media_type": "audio",
        "metadata":   {"duration_seconds": duration, "transcript": transcript},
        "error":      None,
    }


# ──────────────────────────────────────────────
# Document pipeline
# ──────────────────────────────────────────────
def _run_document(file_path: str, style: str, progress_cb) -> dict:
    _progress(progress_cb, 20, "Extracting text from document...")
    result = extract_text(file_path)

    if result["error"]:
        return _error_result("document", result["error"])

    text = result["text"]
    word_count = result["word_count"]
    _progress(progress_cb, 50, f"Extracted {word_count} words. Summarizing...")

    # Route to chunked summarizer for long docs
    if word_count > 6000:
        _progress(progress_cb, 55, "Long document — using chunked summarization...")
        summary = summarize_long_text(text)
    else:
        summary = summarize_text(text, style=style)

    _progress(progress_cb, 100, "Done")
    return {
        "summary":    summary,
        "media_type": "document",
        "metadata":   {"word_count": word_count, "file_type": result["file_type"]},
        "error":      None,
    }


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────
def _progress(cb, percent: int, message: str):
    if cb:
        try:
            cb(percent, message)
        except Exception:
            pass


def _cleanup(path: str):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def _error_result(media_type: str, error: str) -> dict:
    return {"summary": "", "media_type": media_type, "metadata": {}, "error": error}
