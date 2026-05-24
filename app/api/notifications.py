import logging
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Notification
from app.utils.validators import validate_notification

bp = Blueprint("notifications", __name__)
logger = logging.getLogger(__name__)

@bp.route("/notifications", methods=["POST"])
def create_notification():
    data = request.get_json(silent=True) or {}
    logger.info(f"POST /api/v1/notifications | body={data}")

    ok, error = validate_notification(data)
    if not ok:
        return jsonify({"error": error}), 400

    notification = Notification(
        type=data["type"], recipient=data["recipient"],
        subject=data.get("subject"), message=data["message"], status="pending",
    )
    db.session.add(notification)
    db.session.commit()

    return jsonify({"id": notification.id, "status": "queued"}), 201

@bp.route("/notifications/<notification_id>", methods=["GET"])
def get_notification(notification_id):
    notification = Notification.query.get(notification_id)
    if not notification:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"id": notification.id, "status": notification.status, "error": notification.error_text}), 200

@bp.route("/notifications", methods=["GET"])
def list_notifications():
    status_filter = request.args.get("status")
    try:
        limit = int(request.args.get("limit", 10))
        offset = int(request.args.get("offset", 0))
    except ValueError:
        return jsonify({"error": "limit and offset must be integers"}), 400

    query = Notification.query
    if status_filter:
        query = query.filter(Notification.status == status_filter)

    items = query.order_by(Notification.created_at.desc()).limit(limit).offset(offset).all()
    
    return jsonify({
        "total": query.count(), "limit": limit, "offset": offset,
        "items": [n.to_dict() for n in items],
    }), 200