import os

class Config:
    """Base Configuration."""
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500 MB upload limit
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///summarizeai.db")
    REDIS_URL = os.getenv("REDIS_URL")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

class DevelopmentConfig(Config):
    """Development Configuration."""
    DEBUG = True
    ENV = "development"

class ProductionConfig(Config):
    """Production Configuration."""
    DEBUG = False
    ENV = "production"
    # In production, default values should ideally be overridden by actual env vars
