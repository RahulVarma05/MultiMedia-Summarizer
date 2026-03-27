from datetime import datetime, timezone
from user_model import db


class Summary(db.Model):
    __tablename__ = "summaries"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # File info
    filename    = db.Column(db.String(256), nullable=False)
    file_path   = db.Column(db.String(512), nullable=False)
    file_size   = db.Column(db.Integer)               # bytes
    media_type  = db.Column(db.String(20))            # image|video|audio|document

    # Result
    summary     = db.Column(db.Text)
    metadata_   = db.Column("metadata", db.JSON)      # duration, word_count, etc.
    style       = db.Column(db.String(20), default="concise")

    # Task tracking (Celery)
    task_id     = db.Column(db.String(64), unique=True)
    status      = db.Column(db.String(20), default="pending")
    # pending | processing | done | failed
    error       = db.Column(db.Text)
    progress    = db.Column(db.Integer, default=0)    # 0–100

    created_at  = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = db.Column(db.DateTime)

    def mark_done(self, summary: str, metadata: dict = None):
        self.summary      = summary
        self.metadata_    = metadata or {}
        self.status       = "done"
        self.progress     = 100
        self.completed_at = datetime.now(timezone.utc)

    def mark_failed(self, error: str):
        self.error        = error
        self.status       = "failed"
        self.completed_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict:
        return {
            "id":           self.id,
            "filename":     self.filename,
            "media_type":   self.media_type,
            "summary":      self.summary,
            "metadata":     self.metadata_,
            "style":        self.style,
            "status":       self.status,
            "progress":     self.progress,
            "error":        self.error,
            "task_id":      self.task_id,
            "created_at":   self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }

    def __repr__(self):
        return f"<Summary {self.id} [{self.status}] {self.filename}>"
