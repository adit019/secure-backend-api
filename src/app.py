from flask import Flask, jsonify, request
from functools import wraps
from .db import init_db
from .auth import create_user, verify_user, mint_jwt, verify_jwt
from .validation import RegisterIn, LoginIn, TaskCreateIn, TaskPatchIn
from .tasks import list_tasks, create_task, patch_task, run_task_async

def create_app():
    app = Flask(__name__)
    init_db()

    def auth_required(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            hdr = request.headers.get("Authorization", "")
            token = hdr.replace("Bearer ", "", 1) if hdr.startswith("Bearer ") else None
            sub = verify_jwt(token) if token else None
            if not sub:
                return jsonify({"error": "unauthorized"}), 401
            request.user = sub  # type: ignore
            return fn(*args, **kwargs)
        return wrapper

    @app.post("/auth/register")
    def register():
        payload = RegisterIn.model_validate_json(request.data or b"{}")
        if not create_user(payload.username, payload.password):
            return jsonify({"error":"username_taken"}), 409
        return jsonify({"status":"ok"}), 201

    @app.post("/auth/login")
    def login():
        payload = LoginIn.model_validate_json(request.data or b"{}")
        if not verify_user(payload.username, payload.password):
            return jsonify({"error":"invalid_credentials"}), 401
        return jsonify({"token": mint_jwt(payload.username)})

    @app.get("/tasks")
    @auth_required
    def tasks_get():
        return jsonify(list_tasks(request.user))  # JSON only; prevents XSS via templates

    @app.post("/tasks")
    @auth_required
    def tasks_create():
        payload = TaskCreateIn.model_validate_json(request.data or b"{}")
        tid = create_task(request.user, payload.title)
        return jsonify({"id": tid, "status":"queued"}), 201

    @app.patch("/tasks/<int:tid>")
    @auth_required
    def tasks_patch(tid: int):
        payload = TaskPatchIn.model_validate_json(request.data or b"{}")
        if not patch_task(request.user, tid, payload.title, payload.status):
            return jsonify({"error":"not_found"}), 404
        return jsonify({"status":"ok"})

    @app.post("/tasks/<int:tid>/run")
    @auth_required
    def tasks_run(tid: int):
        run_task_async(request.user, tid)
        return jsonify({"status":"scheduled"})

    @app.get("/healthz")
    def healthz():
        return jsonify({"ok": True})

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
