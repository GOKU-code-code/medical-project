from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db
from models.blood_report import BloodReport, BloodValue
from services import ocr_service, nlp_service
from utils.file_handler import allowed_file, save_upload

blood_bp = Blueprint("blood_report", __name__)


@blood_bp.route("/upload", methods=["POST"])
@jwt_required()
def upload_report():
    user_id = get_jwt_identity()

    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file uploaded"}), 400

    file = request.files["file"]
    if file.filename == "" or not allowed_file(file.filename, current_app.config["ALLOWED_REPORT_EXT"]):
        return jsonify({"success": False, "error": "Invalid file type. Use PDF, PNG, or JPG"}), 400

    path = save_upload(file, current_app.config["UPLOAD_FOLDER_REPORTS"])

    try:
        raw_text = ocr_service.extract_text(path)
        findings = ocr_service.parse_blood_values(raw_text)
        summary = nlp_service.explain_report_summary(findings)
    except Exception as e:
        return jsonify({"success": False, "error": f"Failed to process report: {str(e)}"}), 500

    report = BloodReport(
        user_id=user_id,
        file_path=path,
        extracted_text=raw_text[:5000],
        report_type=request.form.get("report_type", "General"),
        summary=summary,
    )
    db.session.add(report)
    db.session.flush()

    for f in findings:
        db.session.add(BloodValue(report_id=report.id, **f))

    db.session.commit()

    return jsonify({"success": True, "data": report.to_dict()}), 201


@blood_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
    user_id = get_jwt_identity()
    reports = BloodReport.query.filter_by(user_id=user_id).order_by(BloodReport.created_at.desc()).all()
    return jsonify({"success": True, "data": [r.to_dict(include_values=False) for r in reports]})


@blood_bp.route("/<int:report_id>", methods=["GET"])
@jwt_required()
def get_report(report_id):
    user_id = get_jwt_identity()
    report = BloodReport.query.filter_by(id=report_id, user_id=user_id).first()
    if not report:
        return jsonify({"success": False, "error": "Report not found"}), 404
    return jsonify({"success": True, "data": report.to_dict()})
