from datetime import datetime, timedelta
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.health_record import HealthRecord
from models.blood_report import BloodReport
from models.xray_analysis import XrayAnalysis
from models.calorie_log import CalorieLog, WaterLog

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/overview", methods=["GET"])
@jwt_required()
def overview():
    user_id = get_jwt_identity()

    latest_health = HealthRecord.query.filter_by(user_id=user_id).order_by(HealthRecord.created_at.desc()).first()
    recent_reports = BloodReport.query.filter_by(user_id=user_id).order_by(BloodReport.created_at.desc()).limit(5).all()
    recent_xrays = XrayAnalysis.query.filter_by(user_id=user_id).order_by(XrayAnalysis.created_at.desc()).limit(5).all()

    today = datetime.utcnow().date()
    start = datetime.combine(today, datetime.min.time())
    end = start + timedelta(days=1)
    today_calories = sum(
        m.calories for m in CalorieLog.query.filter(
            CalorieLog.user_id == user_id, CalorieLog.logged_at >= start, CalorieLog.logged_at < end
        ).all()
    )
    today_water = sum(
        w.amount_ml for w in WaterLog.query.filter(
            WaterLog.user_id == user_id, WaterLog.logged_at >= start, WaterLog.logged_at < end
        ).all()
    )

    return jsonify({
        "success": True,
        "data": {
            "health_score": latest_health.health_score if latest_health else None,
            "bmi": latest_health.bmi if latest_health else None,
            "calories_today": today_calories,
            "water_today_ml": today_water,
            "recent_reports": [r.to_dict(include_values=False) for r in recent_reports],
            "recent_xrays": [x.to_dict() for x in recent_xrays],
        }
    })


@dashboard_bp.route("/trends", methods=["GET"])
@jwt_required()
def trends():
    user_id = get_jwt_identity()
    records = HealthRecord.query.filter_by(user_id=user_id).order_by(HealthRecord.created_at.asc()).all()

    return jsonify({
        "success": True,
        "data": {
            "dates": [r.created_at.strftime("%Y-%m-%d") for r in records],
            "health_score": [r.health_score for r in records],
            "bmi": [r.bmi for r in records],
            "blood_sugar": [r.blood_sugar for r in records],
            "weight_kg": [r.weight_kg for r in records],
        }
    })
