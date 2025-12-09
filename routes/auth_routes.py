from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User
import jwt
from datetime import datetime, timedelta
from config import config

auth_bp = Blueprint("auth", __name__)

# Generate JWT token
def create_jwt(user_id):
    payload = {
        "user_id": user_id,
        "exp": datetime.utcnow() + timedelta(hours=12)
    }
    return jwt.encode(payload, config.SECRET_KEY, algorithm="HS256")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    
    # Validate required fields
    if not data or not all(k in data for k in ("username", "email", "password")):
        return jsonify({"error": "username, email, and password are required"}), 400

    # Check existing user
    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "User with this email already exists"}), 400

    # Create user
    pw_hash = generate_password_hash(data["password"], method="pbkdf2:sha256", salt_length=16)
    user = User(username=data["username"], email=data["email"], password_hash=pw_hash)
    
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User registered!", "user_id": user.id}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    
    # Validate fields
    if not data or not all(k in data for k in ("email", "password")):
        return jsonify({"error": "Email and password are required"}), 400

    user = User.query.filter_by(email=data["email"]).first()
    
    if not user or not check_password_hash(user.password_hash, data["password"]):
        return jsonify({"error": "Invalid email or password"}), 401

    # Create JWT token
    token = create_jwt(user.id)

    return jsonify({
        "message": "Login successful!",
        "token": token,
        "user_id": user.id
    }), 200
