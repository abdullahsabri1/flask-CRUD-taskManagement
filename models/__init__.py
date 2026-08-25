import mongoengine as db
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()

def init_db(app):
    mongo_uri = app.config.get("MONGODB_SETTINGS", {}).get(
        "host", "mongodb://127.0.0.1:27017/tasks_db"
    )
    db.connect(host=mongo_uri)

from .userModel import User
from .taskModel import Task

__all__ = ["db", "bcrypt", "init_db", "User", "Task"]