from flask import Blueprint, request, jsonify, g
from auth import require_user
from firebase.firebase_config import list_tasks, add_task, set_task_completed

tasks_bp = Blueprint("tasks", __name__)

@tasks_bp.get("/tasks")
@require_user
def get_tasks():
    return jsonify(list_tasks(g.user_id))

@tasks_bp.post("/tasks")
@require_user
def create_task():
    body = request.get_json(silent=True) or {}
    title = str(body.get("title", "")).strip()
    if not title or len(title) > 120:
        return jsonify({"error": "Task title must contain 1 to 120 characters."}), 400
    return jsonify(add_task(g.user_id, title)), 201

@tasks_bp.patch("/tasks/<task_id>")
@require_user
def update_task(task_id):
    body = request.get_json(silent=True) or {}
    if not isinstance(body.get("completed"), bool):
        return jsonify({"error": "completed must be true or false."}), 400
    item = set_task_completed(g.user_id, task_id, body["completed"])
    if item is None: return jsonify({"error": "Task not found."}), 404
    return jsonify(item)
