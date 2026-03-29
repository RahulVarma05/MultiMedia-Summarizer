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
    env = os.getenv("FLASK_ENV", "development").lower()
    if env == "production":
        app.config.from_object("config.ProductionConfig")
    else:
        app.config.from_object("config.DevelopmentConfig")

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # ── Extensions ────────────────────────────
    from models.user_model import db, bcrypt
    db.init_app(app)
    bcrypt.init_app(app)

    redis_url = app.config.get("REDIS_URL")
    if redis_url:
        socketio.init_app(
            app,
            cors_allowed_origins="*",
            message_queue=redis_url,
            async_mode="eventlet",
        )
    else:
        socketio.init_app(
            app,
            cors_allowed_origins="*",
            message_queue=None,
        )

    # ── Blueprints ────────────────────────────
    from routes.health  import bp as health_bp
    from routes.analyze import bp as analyze_bp
    from routes.upload  import bp as upload_bp
    from routes.auth    import bp as auth_bp
    from routes.extra   import bp as extra_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(analyze_bp, url_prefix="/api")
    app.register_blueprint(upload_bp,  url_prefix="/api")
    app.register_blueprint(auth_bp,    url_prefix="/api/auth")
    app.register_blueprint(extra_bp,   url_prefix="/api")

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
