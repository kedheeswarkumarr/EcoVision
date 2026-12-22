from flask import Blueprint,jsonify,g
from auth import require_user
from firebase.firebase_config import list_activities
from services.groq_service import make_recommendations
recommendations_bp=Blueprint("recommendations",__name__)
@recommendations_bp.post("/recommendations")
@require_user
def recommend():
    rows=list_activities(g.user_id)
    summary={}
    for r in rows:
        k=r.get("category","other");summary[k]=summary.get(k,0)+float(r.get("emissions_kg",0))
    try:return jsonify({"recommendations":make_recommendations(summary)})
    except Exception:return jsonify({"recommendations":["Combine nearby errands into one journey where practical.","Try a lower-emission travel option for a suitable short trip.","Plan meals to reduce food waste and explore plant-forward choices.","Switch off lights and appliances when they are not needed."]})
