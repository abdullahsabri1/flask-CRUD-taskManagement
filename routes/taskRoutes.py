from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson.errors import InvalidId
from models import Task, User

task_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")

VALID_STATUSES = {"todo", "in_progress", "done"}
VALID_PRIORITIES = {"low", "medium", "high", "urgent"}
 
@task_bp.route("", methods=["POST"])
@jwt_required()
def create_task():
    user_id = get_jwt_identity()
    user = User.objects(id=user_id).first()
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404

    data = request.get_json() or {}
    title = data.get("title")
    if not title or not isinstance(title, str) or not title.strip():
        return jsonify({"success": False, "message": "Field 'title' is required"}), 400

    status = data.get("status", "todo")
    if status not in VALID_STATUSES:
        return jsonify({"success": False, "message": f"Invalid status. Allowed: {list(VALID_STATUSES)}"}), 400

    priority = data.get("priority", "medium")
    if priority not in VALID_PRIORITIES:
        return jsonify({"success": False, "message": f"Invalid priority. Allowed: {list(VALID_PRIORITIES)}"}), 400

    task = Task(
        title=title.strip(),
        description=data.get("description"),
        status=status,
        priority=priority,
        due_date=data.get("due_date"),
        user=user
    )
    task.save()

    return jsonify({"success": True, "message": "Task created", "data": task.to_dict()}), 201

 
@task_bp.route("", methods=["GET"])
@jwt_required()
def get_tasks():
    user_id = get_jwt_identity()
    status = request.args.get("status")
    priority = request.args.get("priority")
    search = request.args.get("search")
    page = max(request.args.get("page", 1, type=int), 1)
    limit = max(request.args.get("limit", 10, type=int), 1)

    query = {"user": user_id}
    if status:
        query["status"] = status
    if priority:
        query["priority"] = priority
    if search:
        query["title__icontains"] = search.strip()

    tasks_qs = Task.objects(**query).order_by("-created_at")
    total = tasks_qs.count()
    offset = (page - 1) * limit
    tasks = tasks_qs.skip(offset).limit(limit)

    return jsonify({
        "success": True,
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit if total > 0 else 0,
        "data": [t.to_dict() for t in tasks]
    }), 200

 
@task_bp.route("/<string:task_id>", methods=["GET"])
@jwt_required()
def get_task(task_id: str):
    user_id = get_jwt_identity()
    try:
        task = Task.objects(id=task_id, user=user_id).first()
    except (InvalidId, Exception):
        return jsonify({"success": False, "message": "Invalid Task ID format"}), 400

    if not task:
        return jsonify({"success": False, "message": "Task not found"}), 404

    return jsonify({"success": True, "data": task.to_dict()}), 200

 
@task_bp.route("/<string:task_id>", methods=["PUT", "PATCH"])
@jwt_required()
def update_task(task_id: str):
    user_id = get_jwt_identity()
    try:
        task = Task.objects(id=task_id, user=user_id).first()
    except (InvalidId, Exception):
        return jsonify({"success": False, "message": "Invalid Task ID format"}), 400

    if not task:
        return jsonify({"success": False, "message": "Task not found"}), 404

    data = request.get_json() or {}

    if "status" in data and data["status"] not in VALID_STATUSES:
        return jsonify({"success": False, "message": f"Invalid status. Allowed: {list(VALID_STATUSES)}"}), 400

    if "priority" in data and data["priority"] not in VALID_PRIORITIES:
        return jsonify({"success": False, "message": f"Invalid priority. Allowed: {list(VALID_PRIORITIES)}"}), 400

    task.title = data.get("title", task.title)
    task.description = data.get("description", task.description)
    task.status = data.get("status", task.status)
    task.priority = data.get("priority", task.priority)
    task.due_date = data.get("due_date", task.due_date)
    task.save()

    return jsonify({"success": True, "message": "Task updated", "data": task.to_dict()}), 200

 
@task_bp.route("/<string:task_id>", methods=["DELETE"])
@jwt_required()
def delete_task(task_id: str):
    user_id = get_jwt_identity()
    try:
        task = Task.objects(id=task_id, user=user_id).first()
    except (InvalidId, Exception):
        return jsonify({"success": False, "message": "Invalid Task ID format"}), 400

    if not task:
        return jsonify({"success": False, "message": "Task not found"}), 404

    task.delete()
    return jsonify({"success": True, "message": "Task deleted successfully"}), 200