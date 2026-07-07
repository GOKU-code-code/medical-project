from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db
from models.chat_history import ChatHistory
from services import chatbot_service

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/chat", methods=["POST"])
@jwt_required()
def chat():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"success": False, "error": "message is required"}), 400

    response = chatbot_service.get_response(message)

    entry = ChatHistory(user_id=user_id, message=message, response=response)
    db.session.add(entry)
    db.session.commit()

    return jsonify({"success": True, "data": entry.to_dict()}), 201


@chat_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
    user_id = get_jwt_identity()
    entries = ChatHistory.query.filter_by(user_id=user_id).order_by(ChatHistory.created_at.asc()).all()
    return jsonify({"success": True, "data": [e.to_dict() for e in entries]})
