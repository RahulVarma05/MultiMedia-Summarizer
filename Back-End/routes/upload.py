import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from file_utils import is_allowed_file, get_media_type

bp = Blueprint("upload", __name__)


@bp.route("/upload", methods=["POST"])
def upload_file():
    """
    POST /api/upload
    Accepts multipart/form-data with field 'file'.
    Returns { file_id, filename, media_type, file_path, size }
    """
    if "file" not in request.files:
        return jsonify({"error": "No file field in request"}), 400

    file = request.files["file"]

    if file.filename == "" or file.filename is None:
        return jsonify({"error": "No file selected"}), 400

    if not is_allowed_file(file.filename):
        return jsonify({"error": "File type not allowed"}), 415

    # Build a unique filename to avoid collisions
    original  = secure_filename(file.filename)
    file_id   = str(uuid.uuid4())
    ext       = os.path.splitext(original)[1]
    stored_as = f"{file_id}{ext}"

    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    save_path = os.path.join(upload_dir, stored_as)

    file.save(save_path)
    file_size  = os.path.getsize(save_path)
    media_type = get_media_type(save_path)

    return jsonify({
        "file_id":    file_id,
        "filename":   original,
        "stored_as":  stored_as,
        "media_type": media_type,
        "file_path":  save_path,
        "size_bytes": file_size,
    }), 201
