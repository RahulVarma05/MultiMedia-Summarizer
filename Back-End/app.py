import os
from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO
from dotenv import load_dotenv

load_dotenv()

socketio = SocketIO()


def create_app():
    app = Flask(__name__)
    CORS(app, origins="*")

    # ── Config ────────────────────────────────
    app.config["SECRET_KEY"]           = os.getenv("SECRET_KEY", "dev-secret-change-me")
    app.config["UPLOAD_FOLDER"]        = os.path.join(os.getcwd(), "uploads")
    app.config["MAX_CONTENT_LENGTH"]   = 500 * 1024 * 1024  # 500 MB upload limit
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///summarizeai.db"   # SQLite fallback for dev
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # ── Extensions ────────────────────────────
    from user_model import db, bcrypt
    db.init_app(app)
    bcrypt.init_app(app)

    socketio.init_app(
        app,
        cors_allowed_origins="*",
        message_queue=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        async_mode="eventlet",
    )

    # ── Blueprints ────────────────────────────
    from routes.health  import bp as health_bp
    from routes.analyze import bp as analyze_bp
    from routes.upload  import bp as upload_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(analyze_bp, url_prefix="/api")
    app.register_blueprint(upload_bp,  url_prefix="/api")

    # ── DB init ───────────────────────────────
    with app.app_context():
        db.create_all()

    # ── SocketIO room management ──────────────
    @socketio.on("join")
    def on_join(data):
        from flask_socketio import join_room
        room = str(data.get("summary_id", ""))
        if room:
            join_room(room)

    @app.route("/")
    def index():
        return {"status": "SummarizeAI backend running"}, 200

    return app


if __name__ == "__main__":
    app = create_app()
    socketio.run(app, debug=True, host="0.0.0.0", port=5000)
