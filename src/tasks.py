import time
from concurrent.futures import ThreadPoolExecutor
from .db import get_conn

_executor = ThreadPoolExecutor(max_workers=8)

def list_tasks(owner: str):
    with get_conn() as c:
        rows = c.execute("SELECT id, owner, title, status, result FROM tasks WHERE owner = ?", (owner,)).fetchall()
        return [dict(r) for r in rows]

def create_task(owner: str, title: str) -> int:
    with get_conn() as c:
        cur = c.execute("INSERT INTO tasks(owner, title, status) VALUES(?,?, 'queued')", (owner, title))
        c.commit()
        return cur.lastrowid

def patch_task(owner: str, tid: int, title: str | None, status: str | None) -> bool:
    with get_conn() as c:
        row = c.execute("SELECT id FROM tasks WHERE id=? AND owner=?", (tid, owner)).fetchone()
        if not row: return False
        if title is not None:
            c.execute("UPDATE tasks SET title=? WHERE id=?", (title, tid))
        if status is not None:
            c.execute("UPDATE tasks SET status=? WHERE id=?", (status, tid))
        c.commit()
        return True

def run_task_async(owner: str, tid: int):
    def _job():
        with get_conn() as c:
            c.execute("UPDATE tasks SET status='running' WHERE id=? AND owner=?", (tid, owner)); c.commit()
        # simulate CPU-bound + IO-bound mix
        time.sleep(0.3)
        result = f"processed:{tid}"
        with get_conn() as c:
            c.execute("UPDATE tasks SET status='done', result=? WHERE id=? AND owner=?", (result, tid, owner))
            c.commit()
    _executor.submit(_job)
