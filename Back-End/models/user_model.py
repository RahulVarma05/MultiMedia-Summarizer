from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
import jwt
import os
import logging

db = SQLAlchemy()
bcrypt = Bcrypt()


class User(db.Model):
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    is_active     = db.Column(db.Boolean, default=True)

    # Relationship: one user → many summaries
    summaries = db.relationship("Summary", backref="user", lazy=True,
                                cascade="all, delete-orphan")

    # ── Auth helpers ──────────────────────────
    def set_password(self, password: str):
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)

    def generate_token(self, expires_in: int = 86400) -> str:
        """Generate a JWT valid for `expires_in` seconds (default 24 h)."""
        payload = {
            "user_id": self.id,
            "exp":     int(datetime.now(timezone.utc).timestamp()) + expires_in,
        }
        return jwt.encode(payload, os.getenv("SECRET_KEY", "dev-secret"),
                          algorithm="HS256")

    @staticmethod
    def verify_token(token: str):
        """Return User or None."""
        try:
            payload = jwt.decode(token, os.getenv("SECRET_KEY", "dev-secret"),
                                 algorithms=["HS256"])
            return User.query.get(payload["user_id"])
        except jwt.ExpiredSignatureError:
            logging.warning("JWT validation failed: Token has expired.")
            return None
        except Exception as e:
            logging.warning(f"JWT validation failed: {str(e)}")
            return None

    def to_dict(self) -> dict:
        return {
            "id":         self.id,
            "username":   self.username,
            "email":      self.email,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self):
        return f"<User {self.username}>"
