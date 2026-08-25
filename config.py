import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "super_secret_flask_key_12345")
    MONGODB_SETTINGS = {
        "host": os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/tasks_db")
    }
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "super_secret_jwt_key_67890")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=1)
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")