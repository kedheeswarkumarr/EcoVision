from flask import Blueprint,request,jsonify,g
from auth import require_user
from services.carbon_calculator import calculate_emissions
from firebase.firebase_config import add_activity,list_activities,delete_activity
from datetime import date

activities_bp=Blueprint("activities",__name__)
@activities_bp.get("/activities")
@require_user
def get_all(): return jsonify(sorted(list_activities(g.user_id),key=lambda x:x.get("date",""),reverse=True))

@activities_bp.post("/activities")
@require_user
def create():
    d=request.get_json(silent=True) or {}
    for k in ["category","activity","quantity","unit"]:
        if k not in d:return jsonify({"error":f"Missing field: {k}"}),400
    try:
        quantity=float(d["quantity"])
        if quantity<=0 or quantity>1000000:raise ValueError()
        emissions=calculate_emissions(d["category"],d["activity"],quantity,d["unit"])
    except (ValueError,TypeError):return jsonify({"error":"Please enter a valid amount and supported activity."}),400
    record={"category":d["category"].lower(),"activity":d["activity"].lower(),"quantity":quantity,"unit":d["unit"].lower(),"date":d.get("date") or date.today().isoformat(),"emissions_kg":round(emissions,3)}
    try:return jsonify(add_activity(g.user_id,record)),201
    except Exception as e:return jsonify({"error":f"Could not save activity: {e}"}),500

@activities_bp.delete("/activities/<activity_id>")
@require_user
def delete(activity_id):
    if delete_activity(g.user_id,activity_id):return jsonify({"deleted":True})
    return jsonify({"error":"Activity not found"}),404
