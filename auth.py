from functools import wraps
from flask import request, jsonify, g
from firebase.firebase_config import verify_token, cloud_mode

def require_user(fn):
    @wraps(fn)
    def wrapper(*args,**kwargs):
        if cloud_mode():
            header=request.headers.get("Authorization","")
            if not header.startswith("Bearer "):
                return jsonify({"error":"Please sign in to continue"}),401
            try: g.user_id=verify_token(header.split(" ",1)[1])["uid"]
            except Exception: return jsonify({"error":"Your session is invalid or expired. Please sign in again."}),401
        else:
            # Local-only demo identity. Never use this fallback for a public deployment.
            g.user_id="local-demo-user"
        return fn(*args,**kwargs)
    return wrapper
