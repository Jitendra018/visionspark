"""Task resource routes. State is process-local for this learning exercise."""
from flask import Blueprint, current_app, jsonify, request, url_for

from auth import protected

tasks_bp = Blueprint("tasks", __name__)


def _store():
    return current_app.extensions["task_store"]


@tasks_bp.get("/tasks")
@protected
def list_tasks(user):
    store = _store()
    status = request.args.get("done")
    if status is not None and status not in {"true", "false"}:
        return jsonify(error="invalid_done_filter", message="done must be true or false"), 400
    items = [task.copy() for task in store["items"].values() if task["owner"] == user]
    if status is not None:
        wanted = status == "true"
        items = [task for task in items if task["done"] is wanted]
    try:
        limit = int(request.args.get("limit", "100"))
    except ValueError:
        return jsonify(error="invalid_limit", message="limit must be an integer from 1 to 100"), 400
    if not 1 <= limit <= 100:
        return jsonify(error="invalid_limit", message="limit must be an integer from 1 to 100"), 400
    return jsonify(items[:limit]), 200


@tasks_bp.post("/tasks")
@protected
def create_task(user):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="invalid_body", message="request body must be a JSON object"), 400
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return jsonify(error="title_required", message="title must be a nonempty string"), 400
    store = _store()
    task_id = store["next_id"]
    store["next_id"] += 1
    task = {"id": task_id, "title": title.strip(), "owner": user, "done": False}
    store["items"][task_id] = task
    return jsonify(task.copy()), 201, {"Location": url_for("tasks.get_task", task_id=task_id)}


@tasks_bp.get("/tasks/<int:task_id>")
@protected
def get_task(user, task_id):
    task = _store()["items"].get(task_id)
    if task is None or task["owner"] != user:
        return jsonify(error="not_found", message="task not found"), 404
    return jsonify(task.copy()), 200


@tasks_bp.patch("/tasks/<int:task_id>")
@protected
def update_task(user, task_id):
    task = _store()["items"].get(task_id)
    if task is None or task["owner"] != user:
        return jsonify(error="not_found", message="task not found"), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="invalid_body", message="request body must be a JSON object"), 400
    if not data or set(data) - {"title", "done"}:
        return jsonify(error="invalid_fields", message="provide title and/or done only"), 400
    if "title" in data and (not isinstance(data["title"], str) or not data["title"].strip()):
        return jsonify(error="invalid_title", message="title must be a nonempty string"), 400
    if "done" in data and type(data["done"]) is not bool:
        return jsonify(error="invalid_done", message="done must be a boolean"), 400
    if "title" in data:
        task["title"] = data["title"].strip()
    if "done" in data:
        task["done"] = data["done"]
    return jsonify(task.copy()), 200


@tasks_bp.delete("/tasks/<int:task_id>")
@protected
def delete_task(user, task_id):
    task = _store()["items"].get(task_id)
    if task is None or task["owner"] != user:
        return jsonify(error="not_found", message="task not found"), 404
    del _store()["items"][task_id]
    return "", 204
