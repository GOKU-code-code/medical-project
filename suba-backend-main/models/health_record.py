from datetime import datetime
from . import db


class HealthRecord(db.Model):
    __tablename__ = "health_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    weight_kg = db.Column(db.Float)
    blood_pressure = db.Column(db.String(20))
    blood_sugar = db.Column(db.Float)
    exercise_level = db.Column(db.String(20))
    sleep_hours = db.Column(db.Float)
    water_intake_l = db.Column(db.Float)
    bmi = db.Column(db.Float)
    health_score = db.Column(db.Float)
    lifestyle_score = db.Column(db.Float)
    risk_level = db.Column(db.String(10))
    suggestions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "weight_kg": self.weight_kg,
            "blood_pressure": self.blood_pressure,
            "blood_sugar": self.blood_sugar,
            "exercise_level": self.exercise_level,
            "sleep_hours": self.sleep_hours,
            "water_intake_l": self.water_intake_l,
            "bmi": self.bmi,
            "health_score": self.health_score,
            "lifestyle_score": self.lifestyle_score,
            "risk_level": self.risk_level,
            "suggestions": self.suggestions,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
