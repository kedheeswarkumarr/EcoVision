import os
from pathlib import Path
_db=None
_app=None

def cloud_mode():
    path=os.getenv("FIREBASE_CREDENTIALS_PATH","serviceAccountKey.json")
    return Path(path).exists()

def _get_db():
    global _db,_app
    if _db is not None:return _db
    path=os.getenv("FIREBASE_CREDENTIALS_PATH","serviceAccountKey.json")
    if not Path(path).exists():return None
    import firebase_admin
    from firebase_admin import credentials,firestore
    if not firebase_admin._apps:
        _app=firebase_admin.initialize_app(credentials.Certificate(path))
    _db=firestore.client()
    return _db

def verify_token(token):
    import firebase_admin
    from firebase_admin import auth
    _get_db()
    return auth.verify_id_token(token)

def get_user_doc(user_id):
    db=_get_db()
    return db.collection("users").document(user_id) if db else None

def add_activity(user_id,record):
    db=_get_db()
    if db:
        ref=db.collection("users").document(user_id).collection("activities").document()
        ref.set(record)
        return {**record,"id":ref.id}
    from storage.sqlite_store import add_activity as local_add
    return local_add(user_id,record)

def list_activities(user_id):
    db=_get_db()
    if db:
        docs=db.collection("users").document(user_id).collection("activities").stream()
        return [{**d.to_dict(),"id":d.id} for d in docs]
    from storage.sqlite_store import list_activities as local_list
    return local_list(user_id)

def delete_activity(user_id,activity_id):
    db=_get_db()
    if db:
        ref=db.collection("users").document(user_id).collection("activities").document(activity_id)
        if not ref.get().exists:return False
        ref.delete();return True
    from storage.sqlite_store import delete_activity as local_delete
    return local_delete(user_id,activity_id)

def get_budget(user_id):
    db=_get_db()
    if db:
        snap=db.collection("users").document(user_id).get()
        return (snap.to_dict() or {}).get("monthly_budget_kg",50) if snap.exists else 50
    from storage.sqlite_store import get_budget as local_get
    return local_get(user_id)

def set_budget(user_id,value):
    db=_get_db()
    if db:
        db.collection("users").document(user_id).set({"monthly_budget_kg":value},merge=True)
    else:
        from storage.sqlite_store import set_budget as local_set
        local_set(user_id,value)


def list_tasks(user_id):
    db=_get_db()
    if db:
        docs=db.collection("users").document(user_id).collection("tasks").stream()
        return [{**d.to_dict(),"id":d.id} for d in docs]
    from storage.task_store import list_tasks as local_list
    return local_list(user_id)

def add_task(user_id,title):
    db=_get_db()
    if db:
        ref=db.collection("users").document(user_id).collection("tasks").document()
        item={"title":title,"completed":False};ref.set(item);return {**item,"id":ref.id}
    from storage.task_store import add_task as local_add
    return local_add(user_id,title)

def set_task_completed(user_id,task_id,completed):
    db=_get_db()
    if db:
        ref=db.collection("users").document(user_id).collection("tasks").document(task_id)
        if not ref.get().exists:return None
        ref.update({"completed":completed});return {**ref.get().to_dict(),"id":task_id}
    from storage.task_store import set_task_completed as local_set
    return local_set(user_id,task_id,completed)
