import re
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
EMAIL_REGEX = r"^[\w\.-]+@[\w\.-]+\.\w+$"

# 1. REGISTER
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({"success": False, "message": "name, email, and password are required"}), 400

    if not re.match(EMAIL_REGEX, email):
        return jsonify({"success": False, "message": "Invalid email address"}), 400

    if len(password) < 6:
        return jsonify({"success": False, "message": "Password must be at least 6 characters"}), 400

    if User.objects(email=email).first():
        return jsonify({"success": False, "message": "Email is already registered"}), 409

    user = User(name=name, email=email)
    user.set_password(password)
    user.save()

    return jsonify({
        "success": True,
        "message": "User registered successfully",
        "data": user.to_dict()
    }), 201

# 2. LOGIN
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"success": False, "message": "email and password are required"}), 400

    user = User.objects(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"success": False, "message": "Invalid email or password"}), 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role}
    )

    return jsonify({
        "success": True,
        "message": "Login successful",
        "token": access_token,
        "user": user.to_dict()
    }), 200