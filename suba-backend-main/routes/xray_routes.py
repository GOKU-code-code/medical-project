import os
import cv2
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db
from models.xray_analysis import XrayAnalysis
from services import xray_service
from utils.file_handler import allowed_file, save_upload

xray_bp = Blueprint("xray", __name__)


@xray_bp.route("/analyze", methods=["POST"])
@jwt_required()
def analyze():
    user_id = get_jwt_identity()

    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file uploaded"}), 400

    file = request.files["file"]
    if file.filename == "" or not allowed_file(file.filename, current_app.config["ALLOWED_IMAGE_EXT"]):
        return jsonify({"success": False, "error": "Invalid file type. Use PNG or JPG"}), 400

    path = save_upload(file, current_app.config["UPLOAD_FOLDER_XRAYS"])

    try:
        result = xray_service.analyze_xray(path)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

    # Save the annotated display image alongside the original
    annotated_path = path.rsplit(".", 1)[0] + "_annotated.jpg"
    cv2.imwrite(annotated_path, result["display_image"])

    record = XrayAnalysis(
        user_id=user_id,
        image_path=path,
        fracture_detected=result["fracture_detected"],
        confidence_score=result["confidence_score"],
        explanation=result["explanation"],
    )
    db.session.add(record)
    db.session.commit()

    data = record.to_dict()
    data["annotated_image_path"] = annotated_path
    return jsonify({"success": True, "data": data}), 201


@xray_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
    user_id = get_jwt_identity()
    records = XrayAnalysis.query.filter_by(user_id=user_id).order_by(XrayAnalysis.created_at.desc()).all()
    return jsonify({"success": True, "data": [r.to_dict() for r in records]})
