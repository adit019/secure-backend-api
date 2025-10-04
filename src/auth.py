import os, time
import jwt
from passlib.hash import bcrypt
from datetime import datetime, timedelta
from .db import get_conn

JWT_SECRET = os.environ.get("JWT_SECRET", "dev-secret-change-me")
JWT_TTL_MIN = int(os.environ.get("JWT_TTL_MIN", "60"))

def create_user(username: str, password: str) -> bool:
    ph = bcrypt.hash(password)
    with get_conn() as c:
        try:
            c.execute("INSERT INTO users(username, password_hash) VALUES(?,?)", (username, ph))
            c.commit()
            return True
        except Exception:
            return False

def verify_user(username: str, password: str) -> bool:
    with get_conn() as c:
        row = c.execute("SELECT password_hash FROM users WHERE username = ?", (username,)).fetchone()
        if not row: return False
        return bcrypt.verify(password, row["password_hash"])

def mint_jwt(sub: str) -> str:
    now = datetime.utcnow()
    payload = {"sub": sub, "iat": int(now.timestamp()), "exp": int((now + timedelta(minutes=JWT_TTL_MIN)).timestamp())}
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def verify_jwt(token: str) -> str | None:
    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return decoded.get("sub")
    except jwt.PyJWTError:
        return None
