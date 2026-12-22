from flask import Blueprint, request, jsonify, g
from auth import require_user
from firebase.firebase_config import list_activities, get_budget
from services.sustainability import BASE_SUGGESTIONS, build_sustainability_summary, build_seven_day_plan
import json, os

coach_bp = Blueprint("coach", __name__)

@coach_bp.post("/coach")
@require_user
def coach():
    body = request.get_json(silent=True) or {}
    question = str(body.get("question") or "Create my personalized sustainability plan.").strip()
    if len(question) > 1000:
        return jsonify({"error": "Question must be 1000 characters or fewer."}), 400
    rows = list_activities(g.user_id)
    summary = build_sustainability_summary(rows, get_budget(g.user_id))
    suggestions = list(BASE_SUGGESTIONS)
    answer = "Start with one repeatable action in your highest logged category. Log activities consistently so your trends become more useful."
    source = "fallback"
    if os.getenv("GROQ_API_KEY"):
        try:
            from groq import Groq
            result = Groq(api_key=os.getenv("GROQ_API_KEY")).chat.completions.create(
                model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                messages=[
                    {"role": "system", "content": "You are EcoTrack's supportive sustainability coach. Use only supplied estimated activity data. Return valid JSON with keys answer (string), weekly_insight (string), suggestions (array of exactly 5 short practical strings). Do not invent savings or claim measurements are verified. Be non-judgmental."},
                    {"role": "user", "content": json.dumps({"question": question, "summary": summary}, ensure_ascii=False)},
                ], temperature=0.3, max_tokens=600,
            )
            content = result.choices[0].message.content.strip()
            parsed = json.loads(content)
            if isinstance(parsed.get("answer"), str) and isinstance(parsed.get("suggestions"), list):
                answer = parsed["answer"]
                if isinstance(parsed.get("weekly_insight"), str) and parsed["weekly_insight"].strip():
                    summary["weekly_insight"] = parsed["weekly_insight"].strip()
                suggestions = [str(x) for x in parsed["suggestions"][:5]]
                if len(suggestions) < 5:
                    suggestions.extend(BASE_SUGGESTIONS[:5-len(suggestions)])
                source = "groq"
        except Exception:
            # Keep the endpoint useful if AI is unavailable or returns malformed data.
            pass
    return jsonify({
        "answer": answer,
        "source": source,
        "suggestions": suggestions[:5],
        "seven_day_plan": build_seven_day_plan(summary["top_category"]),
        "daily_target_kg": summary["daily_target_kg"],
        "weekly_insight": summary["weekly_insight"],
        "weekly_total_kg": summary["weekly_total_kg"],
        "previous_week_total_kg": summary["previous_week_total_kg"],
        "weekly_change_percent": summary["weekly_change_percent"],
        "top_category": summary["top_category"],
    })
