import os
import io
import base64
import tempfile
import uuid
import concurrent.futures

import ffmpeg
from PIL import Image

def get_video_metadata(file_path: str) -> dict:
    """
    uses ffmpeg-python to return a dict with duration, resolution, fps, and codec.
    """
    try:
        probe = ffmpeg.probe(file_path)
        fmt = probe.get("format", {})
        video_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), None)
        
        duration = float(fmt.get("duration", 0))
        
        if not video_stream:
            return {
                "duration": duration,
                "resolution": "0x0",
                "fps": 0,
                "codec": "unknown"
            }
            
        width = video_stream.get("width", 0)
        height = video_stream.get("height", 0)
        
        # Calculate fps safely
        fps_str = video_stream.get("r_frame_rate", "0/1")
        fps = 0
        try:
            num, den = map(int, fps_str.split('/'))
            fps = num / den if den != 0 else 0
        except Exception:
            pass
            
        return {
            "duration": duration,
            "resolution": f"{width}x{height}",
            "fps": fps,
            "codec": video_stream.get("codec_name", "")
        }
    except Exception as e:
        return {"error": str(e)}

def _extract_frames_task(file_path: str, max_frames: int) -> list[str]:
    """Helper to evenly space keyframes and return them as a list of base64 strings."""
    try:
        probe = ffmpeg.probe(file_path)
        duration = float(probe.get("format", {}).get("duration", 0))
    except Exception:
        duration = 0
        
    if duration <= 0:
        timestamps = [0]
    else:
        step = duration / (max_frames + 1)
        timestamps = [step * (i + 1) for i in range(max_frames)]
        
    frames_b64 = []
    for ts in timestamps:
        try:
            out, _ = (
                ffmpeg
                .input(file_path, ss=ts)
                .output("pipe:", vframes=1, format="image2", vcodec="mjpeg")
                .run(capture_stdout=True, quiet=True)
            )
            img = Image.open(io.BytesIO(out)).convert("RGB")
            # Downscale slightly to manage memory and API payloads
            img.thumbnail((512, 512))
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=75)
            # Encode as base64 string
            frames_b64.append(base64.b64encode(buf.getvalue()).decode("utf-8"))
        except Exception:
            continue
            
    return frames_b64

def _extract_audio_task(file_path: str) -> str:
    """Helper to extract the audio track to a temporary WAV file."""
    try:
        tmp_name = f"extracted_audio_{uuid.uuid4().hex[:8]}.wav"
        out_path = os.path.join(tempfile.gettempdir(), tmp_name)
        (
            ffmpeg
            .input(file_path)
            .output(out_path, ac=1, ar=16000, format="wav")
            .run(quiet=True, overwrite_output=True)
        )
        return out_path
    except Exception:
        return ""

def extract_frames_and_audio_parallel(file_path: str, max_frames: int = 8) -> tuple[list[str], str]:
    """
    Uses ffmpeg to extract evenly-spaced keyframes as base64-encoded JPEG strings,
    and simultaneously extracts the audio track to a temp WAV file.
    
    Uses concurrent.futures.ThreadPoolExecutor for parallelization.
    Returns: (list_of_base64_strings, audio_path)
    """
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        frames_future = executor.submit(_extract_frames_task, file_path, max_frames)
        audio_future = executor.submit(_extract_audio_task, file_path)
        
        frames_b64 = frames_future.result()
        audio_path = audio_future.result()
        
    return frames_b64, audio_path
