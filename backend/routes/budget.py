from flask import Blueprint,request,jsonify,g
from auth import require_user
from firebase.firebase_config import get_budget,set_budget
budget_bp=Blueprint("budget",__name__)
@budget_bp.get("/budget")
@require_user
def read():return jsonify({"monthly_budget_kg":get_budget(g.user_id)})
@budget_bp.put("/budget")
@require_user
def update():
    d=request.get_json(silent=True) or {}
    try:value=float(d.get("monthly_budget_kg",0))
    except (ValueError,TypeError):return jsonify({"error":"Budget must be a number"}),400
    if not 1<=value<=100000:return jsonify({"error":"Budget must be between 1 and 100000 kg"}),400
    set_budget(g.user_id,value)
    return jsonify({"monthly_budget_kg":value})
