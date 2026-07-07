from datetime import datetime
from . import db


class BloodReport(db.Model):
    __tablename__ = "blood_reports"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    file_path = db.Column(db.String(255))
    extracted_text = db.Column(db.Text)
    report_type = db.Column(db.String(20), default="General")
    summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    values = db.relationship("BloodValue", backref="report", cascade="all, delete-orphan")

    def to_dict(self, include_values=True):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "report_type": self.report_type,
            "summary": self.summary,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_values:
            data["values"] = [v.to_dict() for v in self.values]
        return data


class BloodValue(db.Model):
    __tablename__ = "blood_values"

    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey("blood_reports.id"), nullable=False)
    parameter_name = db.Column(db.String(100))
    value = db.Column(db.Float)
    unit = db.Column(db.String(20))
    reference_low = db.Column(db.Float)
    reference_high = db.Column(db.Float)
    status = db.Column(db.String(10))  # Low, Normal, High

    def to_dict(self):
        return {
            "parameter_name": self.parameter_name,
            "value": self.value,
            "unit": self.unit,
            "reference_low": self.reference_low,
            "reference_high": self.reference_high,
            "status": self.status,
        }
