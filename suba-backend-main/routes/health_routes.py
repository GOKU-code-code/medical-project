from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db
from models.health_record import HealthRecord
from services import ml_service

health_bp = Blueprint("health", __name__)


@health_bp.route("/assessment", methods=["POST"])
@jwt_required()
def submit_assessment():
    user_id = get_jwt_identity()
    data = request.get_json() or {}

    required = ["height_cm", "weight_kg", "blood_pressure", "blood_sugar", "exercise_level", "sleep_hours", "water_intake_l"]
    missing = [f for f in required if data.get(f) is None]
    if missing:
        return jsonify({"success": False, "error": f"Missing fields: {', '.join(missing)}"}), 400

    height_cm = float(data["height_cm"])
    weight_kg = float(data["weight_kg"])
    blood_sugar = float(data["blood_sugar"])
    exercise_level = data["exercise_level"]
    sleep_hours = float(data["sleep_hours"])
    water_intake_l = float(data["water_intake_l"])

    try:
        bp_systolic = float(str(data["blood_pressure"]).split("/")[0])
    except (ValueError, IndexError):
        bp_systolic = 120.0

    bmi = ml_service.compute_bmi(weight_kg, height_cm)
    bmi_category = ml_service.classify_bmi(bmi)
    age = data.get("age", 30)

    risk = ml_service.predict_diabetes_risk(age, bmi, blood_sugar, bp_systolic, exercise_level)
    lifestyle = ml_service.predict_lifestyle_score(sleep_hours, water_intake_l, exercise_level, blood_sugar)
    health_score = ml_service.compute_health_score(bmi, blood_sugar, bp_systolic, exercise_level, sleep_hours, water_intake_l)
    suggestions = ml_service.generate_suggestions(bmi_category, risk["risk_level"], exercise_level, sleep_hours, water_intake_l)

    record = HealthRecord(
        user_id=user_id,
        weight_kg=weight_kg,
        blood_pressure=data["blood_pressure"],
        blood_sugar=blood_sugar,
        exercise_level=exercise_level,
        sleep_hours=sleep_hours,
        water_intake_l=water_intake_l,
        bmi=bmi,
        health_score=health_score,
        lifestyle_score={"Poor": 33, "Average": 66, "Good": 100}.get(lifestyle, 50),
        risk_level=risk["risk_level"],
        suggestions="\n".join(suggestions),
    )
    db.session.add(record)
    db.session.commit()

    result = record.to_dict()
    result["bmi_category"] = bmi_category
    result["lifestyle_category"] = lifestyle
    result["risk_probability"] = risk["probability"]
    result["suggestions"] = suggestions

    return jsonify({"success": True, "data": result}), 201


@health_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
    user_id = get_jwt_identity()
    records = HealthRecord.query.filter_by(user_id=user_id).order_by(HealthRecord.created_at.desc()).all()
    return jsonify({"success": True, "data": [r.to_dict() for r in records]})
