import os
import io
import base64
import tempfile
import threading
from pathlib import Path

import ffmpeg
from PIL import Image

# ──────────────────────────────────────────────
# Scene-aware key frame extraction
# ──────────────────────────────────────────────
def extract_key_frames(video_path: str, max_frames: int = 8) -> list[str]:
    """
    Detects scene cuts with PySceneDetect and extracts one frame
    from the midpoint of each scene. Falls back to uniform sampling
    if no cuts are found.

    Returns a list of base64-encoded JPEG strings (max_frames items).
    Frames are resized to 512px to keep Claude API token cost low.
    """
    try:
        from scenedetect import open_video, SceneManager
        from scenedetect.detectors import ContentDetector

        video = open_video(video_path)
        sm = SceneManager()
        sm.add_detector(ContentDetector(threshold=27.0))
        sm.detect_scenes(video)
        scenes = sm.get_scene_list()

        # Pick midpoint timestamp of each scene
        timestamps = [
            (s[0].get_seconds() + s[1].get_seconds()) / 2
            for s in scenes[:max_frames]
        ]
    except Exception:
        scenes = []
        timestamps = []

    # Fallback: uniform sampling across the video duration
    if not timestamps:
        duration = _get_duration(video_path)
        if duration and duration > 0:
            step = duration / (max_frames + 1)
            timestamps = [step * (i + 1) for i in range(max_frames)]
        else:
            timestamps = [0, 5, 10, 20, 30, 45, 60, 90]

    timestamps = timestamps[:max_frames]
    frames_b64 = []

    for ts in timestamps:
        frame_b64 = _extract_frame_at(video_path, ts)
        if frame_b64:
            frames_b64.append(frame_b64)

    return frames_b64


def _extract_frame_at(video_path: str, timestamp: float) -> str | None:
    """Extract a single frame at `timestamp` seconds, return base64 JPEG or None."""
    try:
        out, _ = (
            ffmpeg
            .input(video_path, ss=timestamp)
            .output("pipe:", vframes=1, format="image2", vcodec="mjpeg")
            .run(capture_stdout=True, quiet=True)
        )
        img = Image.open(io.BytesIO(out)).convert("RGB")
        img.thumbnail((512, 512))                      # keep under ~300KB
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=75)
        return base64.b64encode(buf.getvalue()).decode("utf-8")
    except Exception:
        return None


def _get_duration(video_path: str) -> float | None:
    """Return video duration in seconds using ffprobe."""
    try:
        probe = ffmpeg.probe(video_path)
        return float(probe["format"]["duration"])
    except Exception:
        return None


# ──────────────────────────────────────────────
# Audio extraction (for Whisper transcription)
# ──────────────────────────────────────────────
def extract_audio(video_path: str, out_path: str | None = None) -> str:
    """
    Extract audio from video as a 16kHz mono WAV file.
    Returns the path to the output audio file.
    """
    if out_path is None:
        out_path = video_path + "_audio.wav"

    (
        ffmpeg
        .input(video_path)
        .output(out_path, ac=1, ar=16000, format="wav")
        .run(quiet=True, overwrite_output=True)
    )
    return out_path


# ──────────────────────────────────────────────
# Parallel extraction — frames + audio at the same time
# ──────────────────────────────────────────────
def extract_frames_and_audio_parallel(video_path: str,
                                       max_frames: int = 8) -> tuple[list[str], str]:
    """
    Runs frame extraction and audio extraction in parallel threads.
    Returns (frames_b64_list, audio_path).
    """
    frames_result: list = []
    audio_result: list = []
    errors: list = []

    def run_frames():
        try:
            frames_result.extend(extract_key_frames(video_path, max_frames))
        except Exception as e:
            errors.append(f"frames: {e}")

    def run_audio():
        try:
            path = extract_audio(video_path)
            audio_result.append(path)
        except Exception as e:
            errors.append(f"audio: {e}")

    t1 = threading.Thread(target=run_frames)
    t2 = threading.Thread(target=run_audio)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    audio_path = audio_result[0] if audio_result else ""
    return frames_result, audio_path


# ──────────────────────────────────────────────
# Video metadata helper
# ──────────────────────────────────────────────
def get_video_metadata(video_path: str) -> dict:
    """Return basic video metadata (duration, resolution, fps)."""
    try:
        probe = ffmpeg.probe(video_path)
        fmt = probe.get("format", {})
        video_stream = next(
            (s for s in probe.get("streams", []) if s.get("codec_type") == "video"),
            {}
        )
        return {
            "duration_seconds": float(fmt.get("duration", 0)),
            "width":  video_stream.get("width"),
            "height": video_stream.get("height"),
            "fps":    eval(video_stream.get("r_frame_rate", "0/1")),  # e.g. "30000/1001"
            "format": fmt.get("format_name", ""),
        }
    except Exception as e:
        return {"error": str(e)}
