"""SQLite persistence for user sustainability tasks."""
import sqlite3, json, uuid
from pathlib import Path
DB = Path(__file__).resolve().parents[1] / "ecotrack.db"

def _conn():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY,user_id TEXT NOT NULL,data TEXT NOT NULL)")
    c.commit(); return c

def list_tasks(user_id):
    with _conn() as c: rows = c.execute("SELECT data FROM tasks WHERE user_id=?", (user_id,)).fetchall()
    return [json.loads(r["data"]) for r in rows]

def add_task(user_id, title):
    item = {"id": str(uuid.uuid4()), "title": title, "completed": False}
    with _conn() as c: c.execute("INSERT INTO tasks VALUES(?,?,?)", (item["id"], user_id, json.dumps(item)))
    return item

def set_task_completed(user_id, task_id, completed):
    with _conn() as c:
        row = c.execute("SELECT data FROM tasks WHERE user_id=? AND id=?", (user_id, task_id)).fetchone()
        if not row: return None
        item = json.loads(row["data"]); item["completed"] = completed
        c.execute("UPDATE tasks SET data=? WHERE user_id=? AND id=?", (json.dumps(item), user_id, task_id))
    return item
