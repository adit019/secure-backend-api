# 🔐 Secure Backend API (Flask, JWT, SQLite)

[![CI](https://img.shields.io/github/actions/workflow/status/adit019/secure-backend-api/ci.yml?branch=main)](https://github.com/adit019/secure-backend-api/actions)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Flask](https://img.shields.io/badge/flask-3.x-informational)
![Security](https://img.shields.io/badge/security-JWT%20%7C%20Validation%20%7C%20Param%20Queries-success)

A production-style **REST API** demonstrating:
- **JWT authentication** (register/login)
- **Task management** with a **thread pool** (async runs)
- **SQLite** with **parameterized queries** (SQL injection resistant)
- **Pydantic** request validation (prevents malformed input)
- **Safe JSON** responses (no server-side HTML → mitigates XSS)

> **License:** Proprietary. All rights reserved. See [LICENSE](LICENSE).

---

## 🏗 Architecture

`	ext
Flask (WSGI)
   ├── /auth/register  → create user (bcrypt)
   ├── /auth/login     → issue JWT (HS256)
   └── /tasks[...]     → JWT-gated CRUD + /run → ThreadPoolExecutor job
SQLite (parameterized queries)
Pydantic (request validation) → jsonify() responses only (no templates)
🚀 Quick Start
bash
Copy code
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# secrets
="change-me"   # PowerShell
# export JWT_SECRET=change-me # bash/zsh

python -m src.app
Health:

bash
Copy code
curl http://localhost:8000/healthz
🔑 Auth & Tasks – cURL
bash
Copy code
# Register
curl -s -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"s3cret"}'

# Login → get token
TOKEN=

# Create task
curl -s -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer " -H "Content-Type: application/json" \
  -d '{"title":"demo"}'

# List tasks
curl -s -H "Authorization: Bearer " http://localhost:8000/tasks
🧪 Testing
bash
Copy code
pytest -q
🔒 Security Notes
JWT signed with HS256 (rotate JWT_SECRET; set short TTL via JWT_TTL_MIN).

No SQL string building — all DB access uses ? placeholders.

Validation first: Pydantic rejects unexpected/invalid fields.

JSON only responses — no HTML rendering → mitigates reflected XSS.

Add a reverse-proxy (nginx) + TLS in deployment.

📦 Project Structure
bash
Copy code
src/
  app.py         # Flask app + routes
  auth.py        # register/login + JWT mint/verify
  db.py          # SQLite + schema
  tasks.py       # CRUD + thread pool worker
  validation.py  # Pydantic models
tests/
  test_api.py
postman/collection.json
🧰 CI
GitHub Actions workflow installs deps and runs pytest. See .github/workflows/ci.yml.

📜 License
Copyright © 2025 Adit Sharma.
All rights reserved. See LICENSE.
