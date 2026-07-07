import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    # For quick local dev this defaults to SQLite so the app runs with zero setup.
    # For production / MySQL, set DATABASE_URL, e.g.:
    #   mysql+pymysql://root:password@localhost:3306/suba_health
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(basedir, 'suba.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "change-this-secret-key-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)

    UPLOAD_FOLDER_XRAYS = os.path.join(basedir, "uploads", "xrays")
    UPLOAD_FOLDER_REPORTS = os.path.join(basedir, "uploads", "reports")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

    ALLOWED_IMAGE_EXT = {"png", "jpg", "jpeg"}
    ALLOWED_REPORT_EXT = {"pdf", "png", "jpg", "jpeg"}
