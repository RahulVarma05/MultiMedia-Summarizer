from flask import Blueprint, jsonify

bp = Blueprint("extra", __name__)

@bp.route("/info")
def info():
    return jsonify({"info": "This is an extra route"}), 200
