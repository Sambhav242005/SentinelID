from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from datetime import datetime, timedelta
from config import config

SECRET_KEY = config.JWT_SECRET

def hash_password(password: str) -> str:
    return generate_password_hash(password)

def verify_password(hashed: str, password: str) -> bool:
    return check_password_hash(hashed, password)

def create_jwt(user_id: int) -> str:
    payload = {
        "user_id": user_id,
        "exp": datetime.utcnow() + timedelta(hours=12),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")
