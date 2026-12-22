from flask import Blueprint, request, jsonify, g
from auth import require_user
from firebase.firebase_config import list_activities
coach_bp = Blueprint("coach", __name__)

@coach_bp.post("/coach")
@require_user
def coach():
    body = request.get_json(silent=True) or {}
    question = str(body.get("question", "")).strip()
    if not question or len(question) > 1000:
        return jsonify({"error": "Enter a question of up to 1000 characters."}), 400
    totals = {}
    for row in list_activities(g.user_id):
        category = row.get("category", "other")
        totals[category] = round(totals.get(category, 0) + float(row.get("emissions_kg", 0)), 2)
    import os
    if os.getenv("GROQ_API_KEY"):
        try:
            from groq import Groq
            client = Groq(api_key=os.getenv("GROQ_API_KEY"))
            result = client.chat.completions.create(
                model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                messages=[
                    {"role":"system","content":"You are EcoTrack's friendly sustainability coach. Give concise, practical, non-judgmental guidance. Do not invent user data, exact savings, or claim estimates are verified."},
                    {"role":"user","content":f"Estimated logged category totals (kg CO2e): {totals}. Question: {question}"}
                ], temperature=0.4, max_tokens=350
            )
            return jsonify({"answer": result.choices[0].message.content.strip(), "source":"groq"})
        except Exception:
            pass
    return jsonify({"answer":"I can help you make a practical plan. Review your highest-emission category, choose one small change you can repeat this week, and log the result. Your current logged category totals are " + (str(totals) if totals else "empty") + ". Add a few activities for more tailored guidance.", "source":"fallback"})
