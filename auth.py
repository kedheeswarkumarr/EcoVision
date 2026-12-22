from flask import Blueprint,jsonify
from auth import require_user
auth_bp=Blueprint("auth",__name__)
@auth_bp.get("/me")
@require_user
def me():
    from flask import g
    return jsonify({"uid":g.user_id})
