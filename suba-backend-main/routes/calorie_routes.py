from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db
from models.calorie_log import CalorieLog, WaterLog, ExerciseLog

calorie_bp = Blueprint("calorie", __name__)


@calorie_bp.route("/meal", methods=["POST"])
@jwt_required()
def log_meal():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    if not data.get("meal_name") or data.get("calories") is None:
        return jsonify({"success": False, "error": "meal_name and calories are required"}), 400

    log = CalorieLog(
        user_id=user_id,
        meal_name=data["meal_name"],
        calories=float(data["calories"]),
        meal_type=data.get("meal_type", "Snack"),
    )
    db.session.add(log)
    db.session.commit()
    return jsonify({"success": True, "data": log.to_dict()}), 201


@calorie_bp.route("/water", methods=["POST"])
@jwt_required()
def log_water():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    if data.get("amount_ml") is None:
        return jsonify({"success": False, "error": "amount_ml is required"}), 400

    log = WaterLog(user_id=user_id, amount_ml=int(data["amount_ml"]))
    db.session.add(log)
    db.session.commit()
    return jsonify({"success": True, "data": log.to_dict()}), 201


@calorie_bp.route("/exercise", methods=["POST"])
@jwt_required()
def log_exercise():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    if not data.get("activity"):
        return jsonify({"success": False, "error": "activity is required"}), 400

    log = ExerciseLog(
        user_id=user_id,
        activity=data["activity"],
        duration_minutes=data.get("duration_minutes", 0),
        calories_burned=data.get("calories_burned", 0),
    )
    db.session.add(log)
    db.session.commit()
    return jsonify({"success": True, "data": log.to_dict()}), 201


@calorie_bp.route("/summary/daily", methods=["GET"])
@jwt_required()
def daily_summary():
    user_id = get_jwt_identity()
    today = datetime.utcnow().date()
    start = datetime.combine(today, datetime.min.time())
    end = start + timedelta(days=1)

    meals = CalorieLog.query.filter(
        CalorieLog.user_id == user_id, CalorieLog.logged_at >= start, CalorieLog.logged_at < end
    ).all()
    water = WaterLog.query.filter(
        WaterLog.user_id == user_id, WaterLog.logged_at >= start, WaterLog.logged_at < end
    ).all()
    exercises = ExerciseLog.query.filter(
        ExerciseLog.user_id == user_id, ExerciseLog.logged_at >= start, ExerciseLog.logged_at < end
    ).all()

    total_calories = sum(m.calories for m in meals)
    total_water = sum(w.amount_ml for w in water)
    total_burned = sum(e.calories_burned or 0 for e in exercises)

    return jsonify({
        "success": True,
        "data": {
            "date": today.isoformat(),
            "total_calories_consumed": total_calories,
            "total_calories_burned": total_burned,
            "net_calories": total_calories - total_burned,
            "total_water_ml": total_water,
            "meals": [m.to_dict() for m in meals],
        }
    })


@calorie_bp.route("/summary/weekly", methods=["GET"])
@jwt_required()
def weekly_summary():
    user_id = get_jwt_identity()
    end = datetime.utcnow()
    start = end - timedelta(days=7)

    meals = CalorieLog.query.filter(
        CalorieLog.user_id == user_id, CalorieLog.logged_at >= start
    ).all()
    water = WaterLog.query.filter(
        WaterLog.user_id == user_id, WaterLog.logged_at >= start
    ).all()

    daily_totals = {}
    for m in meals:
        day = m.logged_at.date().isoformat()
        daily_totals.setdefault(day, 0)
        daily_totals[day] += m.calories

    return jsonify({
        "success": True,
        "data": {
            "period": f"{start.date().isoformat()} to {end.date().isoformat()}",
            "daily_calories": daily_totals,
            "total_water_ml": sum(w.amount_ml for w in water),
            "average_daily_calories": round(sum(daily_totals.values()) / max(len(daily_totals), 1), 1),
        }
    })
