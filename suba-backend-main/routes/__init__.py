def register_routes(app):
    from .auth_routes import auth_bp
    from .health_routes import health_bp
    from .blood_report_routes import blood_bp
    from .xray_routes import xray_bp
    from .calorie_routes import calorie_bp
    from .chat_routes import chat_bp
    from .dashboard_routes import dashboard_bp
    from .assistant_routes import register_assistant_routes

    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")
    app.register_blueprint(health_bp, url_prefix="/api/v1/health")
    app.register_blueprint(blood_bp, url_prefix="/api/v1/blood-report")
    app.register_blueprint(xray_bp, url_prefix="/api/v1/xray")
    app.register_blueprint(calorie_bp, url_prefix="/api/v1/calorie")

    register_assistant_routes(app)          # ⬅️ MOVED UP — real GPT /chat wins first match now

    app.register_blueprint(chat_bp, url_prefix="/api/v1/assistant")  # only /history etc. now used
    app.register_blueprint(dashboard_bp, url_prefix="/api/v1/dashboard")

    print("✅ All routes registered successfully")