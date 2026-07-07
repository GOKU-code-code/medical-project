from datetime import datetime
from . import db


class XrayAnalysis(db.Model):
    __tablename__ = "xray_analysis"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    image_path = db.Column(db.String(255))
    fracture_detected = db.Column(db.Boolean, default=False)
    confidence_score = db.Column(db.Float)
    explanation = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "fracture_detected": self.fracture_detected,
            "confidence_score": self.confidence_score,
            "explanation": self.explanation,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
