import json, os
from src.app import create_app
from src.db import DB_PATH

def setup_module(_m):
    if os.path.exists(DB_PATH): os.remove(DB_PATH)

def test_register_login_and_task_flow():
    app = create_app()
    client = app.test_client()

    # register
    r = client.post("/auth/register", data=json.dumps({"username":"alice","password":"s3cret"}))
    assert r.status_code == 201

    # login
    r = client.post("/auth/login", data=json.dumps({"username":"alice","password":"s3cret"}))
    token = r.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # create task
    r = client.post("/tasks", headers=headers, data=json.dumps({"title":"demo"}))
    assert r.status_code == 201
    tid = r.get_json()["id"]

    # schedule run
    r = client.post(f"/tasks/{tid}/run", headers=headers)
    assert r.status_code == 200

    # list
    r = client.get("/tasks", headers=headers)
    assert r.status_code == 200
    assert isinstance(r.get_json(), list)
