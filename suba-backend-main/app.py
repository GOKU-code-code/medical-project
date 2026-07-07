from dotenv import load_dotenv
load_dotenv()

import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from config import Config
from models import db
from routes import register_routes
from services.ml_service import init_models
from services.assistant_service import init_assistant  # New: GPT service


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # CORS - allow frontend and your deployed URLs
    CORS(app, resources={
        r"/api/*": {
            "origins": os.getenv('CORS_ORIGINS', 'http://localhost:5173').split(','),
            "methods": ["GET", "POST", "PUT", "DELETE"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    db.init_app(app)
    JWTManager(app)
    
    # Initialize rate limiter for GPT protection
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        storage_uri="memory://",  # Use Redis for production
        default_limits=["1000 per day", "100 per hour"]
    )
    app.limiter = limiter  # Make available to routes

    register_routes(app)

    @app.route("/api/v1/health-check")
    def health_check():
        return jsonify({
            "success": True,
            "message": "SUBA Health Care Service API is running"
        })

    @app.route("/uploads/<path:subpath>")
    def serve_upload(subpath):
        # Serves annotated x-ray images etc. for preview in the frontend
        base_dir = os.path.join(os.path.dirname(__file__), "uploads")
        return send_from_directory(base_dir, subpath)

    with app.app_context():
        db.create_all()
        init_models()  # train lightweight ML models once at startup
        init_assistant()  # Initialize GPT assistant

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(
        debug=os.getenv('FLASK_ENV') == 'development',
        host="0.0.0.0",
        port=5000
    )