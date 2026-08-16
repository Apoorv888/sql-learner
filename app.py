import logging
import os
from flask import Flask, jsonify
from config import config
from src.repositories.schema_init import init_db

# Configure structured application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("sql_learner")

def create_app() -> Flask:
    """Application factory for SQL Learner."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static"
    )
    
    # Apply configuration
    app.config.from_object(config)
    
    # Initialize DB schemas on startup
    try:
        init_db()
    except Exception as e:
        logger.error("Failed to initialize database: %s", e, exc_info=True)
    
    # Register blueprints
    from src.routes.views import views_bp
    from src.routes.problems_api import problems_api
    from src.routes.sql_api import sql_api
    from src.routes.session_api import session_api
    from src.routes.progress_api import progress_api
    from src.routes.tutor_api import tutor_api
    
    app.register_blueprint(views_bp)
    app.register_blueprint(problems_api)
    app.register_blueprint(sql_api)
    app.register_blueprint(session_api)
    app.register_blueprint(progress_api)
    app.register_blueprint(tutor_api)
    
    # Health check route
    @app.route("/api/health")
    def health_check():
        return jsonify({
            "status": "healthy",
            "version": "1.0.0",
            "db_path": str(config.DB_PATH),
            "ai_configured": bool(config.GEMINI_API_KEY)
        })
        
    # Global error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": false,
            "error": {"code": "NOT_FOUND", "message": "Resource not found"}
        }), 404

    @app.errorhandler(500)
    def internal_error(error):
        logger.error("Internal server error: %s", error)
        return jsonify({
            "success": false,
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": "An unexpected error occurred"}
        }), 500
        
    return app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", config.PORT))
    host = os.environ.get("HOST", "0.0.0.0")
    logger.info("Starting SQL Learner at http://%s:%s", host, port)
    app.run(host=host, port=port, debug=config.DEBUG)
