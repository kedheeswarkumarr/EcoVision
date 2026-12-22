
from flask import Blueprint, request, jsonify, g, current_app
from auth import require_user
from firebase.firebase_config import list_activities, get_budget
from services.sustainability import (
    BASE_SUGGESTIONS,
    build_sustainability_summary,
    build_seven_day_plan,
)
from groq import Groq
import json
import os

coach_bp = Blueprint("coach", __name__)


@coach_bp.post("/coach")
@require_user
def coach():
    body = request.get_json(silent=True) or {}

    question = str(
        body.get("question") or "Create my personalized sustainability plan."
    ).strip()

    if len(question) > 1000:
        return jsonify({
            "error": "Question must be 1000 characters or fewer."
        }), 400

    rows = list_activities(g.user_id)
    summary = build_sustainability_summary(
        rows,
        get_budget(g.user_id)
    )

    answer = (
        "Start with one repeatable action in your highest logged category. "
        "Log activities consistently so your trends become more useful."
    )
    suggestions = list(BASE_SUGGESTIONS[:5])
    source = "fallback"

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    if api_key:
        try:
            client = Groq(api_key=api_key)

            result = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": """
You are EcoTrack's intelligent personal sustainability coach.

IMPORTANT RULES:
- Answer the user's exact question.
- Give a different, relevant answer for different questions.
- Never repeat a generic answer when the user asks something specific.
- Use the supplied activity data when relevant.
- If activity data is empty, still answer using practical general knowledge.
- Give clear, realistic and actionable advice.
- Be friendly, supportive and non-judgmental.
- Never invent measured environmental savings.

Return ONLY valid JSON in this format:
{
  "answer": "A detailed answer to the user's question",
  "weekly_insight": "A short personalized sustainability insight",
  "suggestions": [
    "Practical suggestion 1",
    "Practical suggestion 2",
    "Practical suggestion 3",
    "Practical suggestion 4",
    "Practical suggestion 5"
  ]
}
"""
                    },
                    {
                        "role": "user",
                        "content": json.dumps({
                            "question": question,
                            "user_activity_summary": summary
                        }, ensure_ascii=False)
                    }
                ],
                temperature=0.7,
                max_tokens=1000,
                response_format={"type": "json_object"}
            )

            content = result.choices[0].message.content
            parsed = json.loads(content)

            if not isinstance(parsed, dict):
                raise ValueError("AI returned an invalid JSON object")

            if not isinstance(parsed.get("answer"), str):
                raise ValueError("AI response is missing its answer")

            if not isinstance(parsed.get("suggestions"), list):
                raise ValueError("AI response is missing suggestions")

            answer = parsed["answer"].strip()

            if not answer:
                raise ValueError("AI returned an empty answer")

            suggestions = [
                str(item).strip()
                for item in parsed["suggestions"][:5]
                if str(item).strip()
            ]

            suggestions.extend(
                BASE_SUGGESTIONS[:5 - len(suggestions)]
            )

            if parsed.get("weekly_insight"):
                summary["weekly_insight"] = str(
                    parsed["weekly_insight"]
                ).strip()

            source = "groq"

            current_app.logger.info(
                "EcoTrack AI Coach successfully generated an answer."
            )

        except Exception:
            current_app.logger.exception(
                "EcoTrack AI Coach Groq request failed."
            )

    else:
        current_app.logger.error(
            "GROQ_API_KEY is missing from the backend environment."
        )

    return jsonify({
        "answer": answer,
        "source": source,
        "suggestions": suggestions[:5],
        "seven_day_plan": build_seven_day_plan(
            summary["top_category"]
        ),
        "daily_target_kg": summary["daily_target_kg"],
        "weekly_insight": summary["weekly_insight"],
        "weekly_total_kg": summary["weekly_total_kg"],
        "previous_week_total_kg": summary["previous_week_total_kg"],
        "weekly_change_percent": summary["weekly_change_percent"],
        "top_category": summary["top_category"],
    })
