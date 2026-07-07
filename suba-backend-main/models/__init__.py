from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import models so SQLAlchemy registers them on db.create_all()
from .user import User  # noqa: E402,F401
from .blood_report import BloodReport, BloodValue  # noqa: E402,F401
from .xray_analysis import XrayAnalysis  # noqa: E402,F401
from .health_record import HealthRecord  # noqa: E402,F401
from .calorie_log import CalorieLog, WaterLog, ExerciseLog  # noqa: E402,F401
from .chat_history import ChatHistory  # noqa: E402,F401
