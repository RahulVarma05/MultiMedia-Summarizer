import anthropic
import base64
import os
from pathlib import Path

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# ──────────────────────────────────────────────
# Plain text summarization
# ──────────────────────────────────────────────
def summarize_text(text: str, context: str = "", style: str = "concise") -> str:
    """
    Summarize plain text with Claude.
    style: 'concise' | 'detailed' | 'bullet'
    """
    style_instructions = {
        "concise":  "Write a concise 2-3 paragraph summary.",
        "detailed": "Write a detailed summary covering all key points, arguments, and conclusions.",
        "bullet":   "Write a summary as a structured bullet list with main topics and sub-points.",
    }
    instruction = style_instructions.get(style, style_instructions["concise"])

    prompt = (
        f"You are an expert summarizer. {instruction}\n\n"
        f"{'Context: ' + context + chr(10) if context else ''}"
        f"Content to summarize:\n\n{text[:48000]}"  # cap at 48k characters (not words) to stay in budget
    )

    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return msg.content[0].text


# ──────────────────────────────────────────────
# Vision summarization (images + optional text)
# ──────────────────────────────────────────────
def summarize_image(image_path: str) -> str:
    """Summarize a single image file."""
    suffix = Path(image_path).suffix.lower()
    media_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                 ".png": "image/png", ".gif": "image/gif", ".webp": "image/webp"}
    media_type = media_map.get(suffix, "image/jpeg")

    with open(image_path, "rb") as f:
        image_b64 = base64.standard_b64encode(f.read()).decode("utf-8")

    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": image_b64}},
                {"type": "text",  "text": "Describe and summarize the key information in this image in detail."},
            ],
        }],
    )
    return msg.content[0].text


# ──────────────────────────────────────────────
# Video summarization — ONE Claude call
# Takes pre-extracted frames (base64) + transcript
# ──────────────────────────────────────────────
def summarize_video_content(transcript: str, frames_b64: list[str],
                            media_type: str = "image/jpeg") -> str:
    """
    Sends up to 8 key frames + full transcript to Claude in a single API call.
    This avoids per-frame API rotation and is the fastest approach.
    """
    content = []

    # Add frames first (visual context)
    for i, frame in enumerate(frames_b64[:8]):  # hard cap at 8
        content.append({
            "type": "image",
            "source": {"type": "base64", "media_type": media_type, "data": frame},
        })

    # Add transcript + instruction
    transcript_block = f"Video transcript:\n{transcript}" if transcript.strip() else "No transcript available."
    content.append({
        "type": "text",
        "text": (
            f"You are summarizing a video. You have been given {len(frames_b64)} key frames "
            f"extracted at scene-change boundaries, plus the full transcript.\n\n"
            f"{transcript_block}\n\n"
            "Please provide:\n"
            "1. A 2-3 sentence overall summary\n"
            "2. Key topics or sections covered\n"
            "3. Any notable visual elements observed\n"
            "4. Main takeaways"
        ),
    })

    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        messages=[{"role": "user", "content": content}],
    )
    return msg.content[0].text


# ──────────────────────────────────────────────
# Long-text chunked summarization
# Used for large PDFs or very long documents
# ──────────────────────────────────────────────
def summarize_long_text(text: str, chunk_size: int = 8000) -> str:
    """
    Splits text into chunks, summarizes each, then does a final
    'summary of summaries' call. Handles documents of any length.
    """
    words = text.split()
    chunks = []
    current = []
    count = 0

    for word in words:
        current.append(word)
        count += 1
        if count >= chunk_size:
            chunks.append(" ".join(current))
            current = []
            count = 0
    if current:
        chunks.append(" ".join(current))

    if len(chunks) == 1:
        return summarize_text(chunks[0])

    # Summarize each chunk
    chunk_summaries = []
    for i, chunk in enumerate(chunks):
        summary = summarize_text(chunk, context=f"Part {i+1} of {len(chunks)}")
        chunk_summaries.append(f"[Part {i+1}]\n{summary}")

    # Final consolidation call
    combined = "\n\n".join(chunk_summaries)
    final_prompt = (
        "You have been given individual summaries of different parts of a long document. "
        "Combine them into a single coherent, well-structured summary:\n\n"
        f"{combined}"
    )
    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        messages=[{"role": "user", "content": final_prompt}],
    )
    return msg.content[0].text
