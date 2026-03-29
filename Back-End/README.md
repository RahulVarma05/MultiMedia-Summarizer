# SummarizeAI — Setup Guide

## Prerequisites
- Python 3.11+
- Node.js 18+
- Redis (for Celery task queue)
- ffmpeg (for video/audio processing)
- Tesseract OCR (for image text extraction)

### Install system deps (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install -y ffmpeg tesseract-ocr redis-server
```

### Install system deps (macOS)
```bash
brew install ffmpeg tesseract redis
brew services start redis
```

---

## Backend Setup

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY and OPENAI_API_KEY

# 4. Start Redis (if not running)
redis-server &

# 5. Start Celery worker (in a separate terminal)
celery -A celery_worker.celery worker --loglevel=info --concurrency=2

# 6. Start Flask dev server
python app.py
```

---

## Frontend Setup

```bash
npm install
npm run dev
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload` | Upload a media file |
| POST | `/api/analyze` | Start summarization (async) |
| GET  | `/api/status/<task_id>` | Poll task progress |
| GET  | `/api/summaries` | List all summaries |
| GET  | `/api/summaries/<id>` | Get a single summary |
| GET  | `/health` | Health check |

---

## Video Summarization — How it works

To avoid slow per-frame API calls:
1. **Scene detection** — PySceneDetect finds cut boundaries automatically
2. **Parallel extraction** — frames and audio are extracted at the same time
3. **Frame resize** — each frame is shrunk to 512px before encoding (reduces token cost)
4. **Single Claude call** — all frames (max 8) + full transcript sent in one request

Typical time: **15–30 seconds** for a 5-minute video.

---

## Project Structure

```
├── app.py              # Flask app factory + SocketIO
├── celery_worker.py    # Celery task definitions
├── media_sum.py        # Main pipeline orchestrator
├── summarizer.py       # Claude API calls
├── video_utils.py      # Scene detection + frame extraction
├── audio_utils.py      # Whisper transcription
├── ocr_utils.py        # Tesseract OCR + PDF extraction
├── file_utils.py       # File type detection + document parsing
├── user_model.py       # SQLAlchemy User model
├── summary_model.py    # SQLAlchemy Summary model
├── routes/
│   ├── upload.py       # POST /api/upload
│   ├── analyze.py      # POST /api/analyze + GET /api/status
│   └── health.py       # GET /health
└── src/                # React frontend
```
