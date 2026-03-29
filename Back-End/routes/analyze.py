import os
from flask import Blueprint, request, jsonify, current_app
from celery_worker import summarize_file_task, celery

bp = Blueprint("analyze", __name__)


@bp.route("/analyze", methods=["POST"])
def analyze():
    """
    POST /api/analyze
    Body (JSON): { "file_path": str, "style": "concise"|"detailed"|"bullet" }

    If DB is configured, creates a Summary row and dispatches a Celery task.
    Falls back to synchronous processing if Celery/DB are unavailable.
    """
    from routes.auth import get_current_user
    user = get_current_user()
    if not user:
        return jsonify({"error": "Unauthorized. Invalid or missing token."}), 401

    data = request.get_json(silent=True) or {}
    file_path = data.get("file_path") or data.get("filePath")
    style     = data.get("style", "concise")

    if not file_path:
        return jsonify({"error": "file_path is required"}), 400

    if not os.path.exists(file_path):
        return jsonify({"error": "File not found on server"}), 404

    # ── Try async path (Celery + DB) ──────────
    try:
        from user_model import db
        from summary_model import Summary

        filename   = os.path.basename(file_path)
        file_size  = os.path.getsize(file_path)

        from file_utils import get_media_type
        media_type = get_media_type(file_path)

        summary_row = Summary(
            user_id    = user.id,
            filename   = filename,
            file_path  = file_path,
            file_size  = file_size,
            media_type = media_type,
            style      = style,
            status     = "pending",
        )
        db.session.add(summary_row)
        db.session.flush()           # get summary_row.id before commit

        task = summarize_file_task.delay(file_path, summary_row.id, style)
        summary_row.task_id = task.id
        db.session.commit()

        return jsonify({
            "task_id":    task.id,
            "summary_id": summary_row.id,
            "status":     "pending",
            "message":    "Processing started. Poll /api/status/<task_id> for updates.",
        }), 202

    except Exception:
        # ── Fallback: synchronous (no Celery/DB) ──
        from media_sum import summarize_file
        result = summarize_file(file_path, style=style)

        if result["error"]:
            return jsonify({"error": result["error"]}), 500

        return jsonify({
            "summary":    result["summary"],
            "media_type": result["media_type"],
            "metadata":   result["metadata"],
            "status":     "done",
        }), 200


@bp.route("/status/<task_id>", methods=["GET"])
def task_status(task_id: str):
    """
    GET /api/status/<task_id>
    Poll this endpoint to check progress.
    Returns { status, percent, message, result }
    """
    task = celery.AsyncResult(task_id)

    if task.state == "PENDING":
        return jsonify({"status": "pending", "percent": 0, "message": "Waiting..."})

    if task.state == "PROGRESS":
        meta = task.info or {}
        return jsonify({
            "status":  "processing",
            "percent": meta.get("percent", 0),
            "message": meta.get("message", ""),
        })

    if task.state == "SUCCESS":
        return jsonify({
            "status":  "done",
            "percent": 100,
            "result":  task.result,
        })

    if task.state == "FAILURE":
        return jsonify({
            "status":  "failed",
            "percent": 0,
            "error":   str(task.info),
        }), 500

    return jsonify({"status": task.state})


@bp.route("/summaries", methods=["GET"])
def list_summaries():
    """
    GET /api/summaries
    Returns all summaries for the current user.
    """
    from routes.auth import get_current_user
    user = get_current_user()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
        
    try:
        from summary_model import Summary
        rows = Summary.query.filter_by(user_id=user.id).order_by(Summary.created_at.desc()).limit(50).all()
        return jsonify([r.to_dict() for r in rows])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.route("/summaries/<int:summary_id>", methods=["GET"])
def get_summary(summary_id: int):
    """GET /api/summaries/<id>"""
    from routes.auth import get_current_user
    user = get_current_user()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
        
    try:
        from summary_model import Summary
        row = Summary.query.get_or_404(summary_id)
        if row.user_id != user.id:
            return jsonify({"error": "Forbidden"}), 403
            
        return jsonify(row.to_dict())
    except Exception as e:
        return jsonify({"error": str(e)}), 500
