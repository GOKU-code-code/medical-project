from datetime import datetime
from . import db


class CalorieLog(db.Model):
    __tablename__ = "calorie_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    meal_name = db.Column(db.String(150))
    calories = db.Column(db.Float)
    meal_type = db.Column(db.String(20))  # Breakfast, Lunch, Dinner, Snack
    logged_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "meal_name": self.meal_name,
            "calories": self.calories,
            "meal_type": self.meal_type,
            "logged_at": self.logged_at.isoformat() if self.logged_at else None,
        }


class WaterLog(db.Model):
    __tablename__ = "water_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount_ml = db.Column(db.Integer)
    logged_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "amount_ml": self.amount_ml,
            "logged_at": self.logged_at.isoformat() if self.logged_at else None,
        }


class ExerciseLog(db.Model):
    __tablename__ = "exercise_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    activity = db.Column(db.String(100))
    duration_minutes = db.Column(db.Integer)
    calories_burned = db.Column(db.Float)
    logged_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "activity": self.activity,
            "duration_minutes": self.duration_minutes,
            "calories_burned": self.calories_burned,
            "logged_at": self.logged_at.isoformat() if self.logged_at else None,
        }
