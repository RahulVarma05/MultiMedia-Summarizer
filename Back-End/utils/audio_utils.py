import os
from pathlib import Path
from openai import OpenAI
from typing import Optional

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Max file size Whisper accepts is 25 MB
WHISPER_MAX_BYTES = 25 * 1024 * 1024


def transcribe(audio_path: str, language: Optional[str] = None) -> str:
    """
    Transcribe an audio file using OpenAI Whisper.
    Supports: mp3, mp4, mpeg, mpga, m4a, wav, webm.

    Falls back to chunked transcription if file > 25 MB.
    Returns the full transcript as a string.
    """
    path = Path(audio_path)
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    file_size = path.stat().st_size

    if file_size > WHISPER_MAX_BYTES:
        return _transcribe_chunked(audio_path, language)

    return _transcribe_file(audio_path, language)


def _transcribe_file(audio_path: str, language: Optional[str]) -> str:
    """Single-file transcription via Whisper."""
    kwargs = {"model": "whisper-1", "response_format": "text"}
    if language:
        kwargs["language"] = language

    with open(audio_path, "rb") as f:
        result = client.audio.transcriptions.create(file=f, **kwargs)
    return result if isinstance(result, str) else result.text


def _transcribe_chunked(audio_path: str, language: Optional[str],
                        chunk_minutes: int = 10) -> str:
    """
    Split audio into chunks using ffmpeg, transcribe each,
    concatenate results. Used when audio > 25 MB.
    """
    import ffmpeg
    import tempfile

    chunk_seconds = chunk_minutes * 60
    probe = ffmpeg.probe(audio_path)
    duration = float(probe["format"]["duration"])
    n_chunks = int(duration // chunk_seconds) + 1

    transcripts = []
    with tempfile.TemporaryDirectory() as tmpdir:
        for i in range(n_chunks):
            start = i * chunk_seconds
            chunk_path = os.path.join(tmpdir, f"chunk_{i}.wav")
            try:
                (
                    ffmpeg
                    .input(audio_path, ss=start, t=chunk_seconds)
                    .output(chunk_path, ac=1, ar=16000, format="wav")
                    .run(quiet=True, overwrite_output=True)
                )
                transcripts.append(_transcribe_file(chunk_path, language))
            except Exception as e:
                transcripts.append(f"[chunk {i} failed: {e}]")

    return " ".join(transcripts)


def get_audio_duration(audio_path: str) -> float:
    """Return duration in seconds."""
    import ffmpeg
    try:
        probe = ffmpeg.probe(audio_path)
        return float(probe["format"]["duration"])
    except Exception:
        return 0.0
