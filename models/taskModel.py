from datetime import datetime
from . import db
from .userModel import User

class Task(db.Document):
    meta = {"collection": "tasks"}

    title = db.StringField(required=True, max_length=200)
    description = db.StringField()
    status = db.StringField(default="todo")
    priority = db.StringField(default="medium")
    due_date = db.StringField()
    created_at = db.DateTimeField(default=datetime.utcnow)
    user = db.ReferenceField(User, required=True, reverse_delete_rule=db.CASCADE)

    def to_dict(self):
        return {
            "id": str(self.id),
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "due_date": self.due_date,
            "user_id": str(self.user.id),
            "created_at": self.created_at.isoformat() if self.created_at else None
        }