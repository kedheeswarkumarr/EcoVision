import sqlite3, json
from pathlib import Path
from datetime import datetime
DB=Path(__file__).resolve().parents[1]/"ecotrack.db"
def conn():
    c=sqlite3.connect(DB);c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS activities(id TEXT PRIMARY KEY,user_id TEXT NOT NULL,data TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS budgets(user_id TEXT PRIMARY KEY,monthly_budget_kg REAL NOT NULL DEFAULT 50)")
    c.commit();return c
def add_activity(user_id,record):
    import uuid
    item={**record,"id":str(uuid.uuid4())}
    with conn() as c:c.execute("INSERT INTO activities VALUES(?,?,?)",(item["id"],user_id,json.dumps(item)))
    return item
def list_activities(user_id):
    with conn() as c:rows=c.execute("SELECT data FROM activities WHERE user_id=?",(user_id,)).fetchall()
    return [json.loads(r["data"]) for r in rows]
def delete_activity(user_id,activity_id):
    with conn() as c:cur=c.execute("DELETE FROM activities WHERE user_id=? AND id=?",(user_id,activity_id))
    return cur.rowcount>0
def get_budget(user_id):
    with conn() as c:row=c.execute("SELECT monthly_budget_kg FROM budgets WHERE user_id=?",(user_id,)).fetchone()
    return row["monthly_budget_kg"] if row else 50
def set_budget(user_id,value):
    with conn() as c:c.execute("INSERT INTO budgets(user_id,monthly_budget_kg) VALUES(?,?) ON CONFLICT(user_id) DO UPDATE SET monthly_budget_kg=excluded.monthly_budget_kg",(user_id,value))
