import os
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from config import Config
from models import bcrypt, init_db
from routes import auth_bp, task_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
 
    init_db(app)
    bcrypt.init_app(app)
    JWTManager(app)
 
    app.register_blueprint(auth_bp)
    app.register_blueprint(task_bp)
 
    @app.route("/health", methods=["GET"])
    def health_check():
        return jsonify({"status": "OK", "message": "Task Management API is active"}), 200
 
    with app.app_context():
        upload_path = app.config.get("UPLOAD_FOLDER", os.path.abspath("uploads"))
        os.makedirs(upload_path, exist_ok=True)

    return app

    
app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)