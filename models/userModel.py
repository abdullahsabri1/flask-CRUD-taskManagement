from datetime import datetime
from . import db, bcrypt

class User(db.Document):
    meta = {"collection": "users"}

    name = db.StringField(required=True, max_length=100)
    email = db.StringField(required=True, unique=True, max_length=120)
    password_hash = db.StringField(required=True)
    role = db.StringField(default="user")
    created_at = db.DateTimeField(default=datetime.utcnow)

    def set_password(self, password: str):
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }