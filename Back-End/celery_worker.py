import os
import sys

# Ensure models and utils are in sys.path since they use implicit relative imports
base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(base_dir, "models"))
sys.path.append(os.path.join(base_dir, "utils"))

from celery import Celery
from flask_socketio import SocketIO
from dotenv import load_dotenv

# Load env vars
load_dotenv()

from app import create_app

# `models.user_model` or if `summary_model` internally uses `from user_model import db`
from models.user_model import db
from models.summary_model import Summary

from utils.media_sum import summarize_file

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Initialize Celery app
celery_app = Celery(
    "celery_worker",
    broker=REDIS_URL,
    backend=REDIS_URL
)

# External SocketIO initialized to emit to rooms 
# (using message_queue allows this process to emit through the main server)
socketio = SocketIO(message_queue=REDIS_URL)

# Create an app instance so we can push an app context for SQLAlchemy
flask_app = create_app()


@celery_app.task(bind=True, name="summarize_file_task")
def summarize_file_task(self, file_path: str, summary_id: int, style: str = "concise"):
    with flask_app.app_context():
        # Retrieve the summary record
        summary_record = Summary.query.get(summary_id)
        if not summary_record:
            return {"error": f"Summary DB row {summary_id} not found."}

        # Optionally store the celery task ID in the record
        if not summary_record.task_id:
            summary_record.task_id = self.request.id
            db.session.commit()

        # Define progress callback
        def progress_cb(percent: int, message: str):
            # Update DB Progress and status
            summary_record.progress = percent
            summary_record.status = "processing"
            db.session.commit()
            
            # Emit real-time progress update via SocketIO to the specific room
            socketio.emit(
                "progress",
                {
                    "summary_id": summary_id,
                    "percent": percent,
                    "message": message
                },
                to=str(summary_id)
            )

        try:
            progress_cb(1, "Starting task...")
            
            # Run the heavy extraction and summarization
            result = summarize_file(file_path, style=style, progress_cb=progress_cb)

            if result.get("error"):
                summary_record.mark_failed(result["error"])
                db.session.commit()
                
                socketio.emit(
                    "error",
                    {"summary_id": summary_id, "error": result["error"]},
                    to=str(summary_id)
                )
            else:
                summary_record.mark_done(
                    summary=result.get("summary", ""),
                    metadata=result.get("metadata", {})
                )
                
                # Ensure the media_type is updated if detected by the summarizer
                if "media_type" in result and result["media_type"]:
                    summary_record.media_type = result["media_type"]
                    
                db.session.commit()
                
                socketio.emit(
                    "completed",
                    {"summary_id": summary_id, "message": "Task completed successfully."},
                    to=str(summary_id)
                )
                
            return result

        except Exception as e:
            error_msg = str(e)
            
            # Handle unexpected exceptions by marking the Summary row as failed
            summary_record.mark_failed(error_msg)
            db.session.commit()
            
            # Emit error to room
            socketio.emit(
                "error",
                {"summary_id": summary_id, "error": error_msg},
                to=str(summary_id)
            )
            raise e
