
from flask import Blueprint, request, jsonify, g, current_app
from auth import require_user
from firebase.firebase_config import list_activities, get_budget
from services.sustainability import (
    BASE_SUGGESTIONS,
    build_sustainability_summary,
    build_seven_day_plan,
)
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

    suggestions = list(BASE_SUGGESTIONS[:5])
    answer = (
        "Start with one repeatable action in your highest logged category. "
        "Log activities consistently to make your sustainability trends more useful."
    )

    weekly_plan = build_seven_day_plan(summary["top_category"])
    source = "fallback"
    ai_error = None

    api_key = os.getenv("GROQ_API_KEY")

    if api_key:
        try:
            from groq import Groq

            client = Groq(api_key=api_key)

            result = client.chat.completions.create(
                model=os.getenv(
                    "GROQ_MODEL",
                    "llama-3.3-70b-versatile"
                ),
                messages=[
                    {
                        "role": "system",
                        "content": """
You are EcoTrack's intelligent personal sustainability coach.

Your job is to answer the user's actual question, not repeat generic advice.

Instructions:
- Read and understand the exact question.
- Give a specific, useful answer relevant to that question.
- Use the supplied activity summary to personalize your advice.
- If the user asks about electricity, focus on electricity.
- If the user asks about plastic, focus on plastic.
- If the user asks about water, focus on water.
- Never invent activity records or measured savings.
- Be practical, supportive and non-judgmental.
- Create five different practical suggestions.
- Create a personalized seven-day action plan.
- Make each day different and actionable.

Return ONLY valid JSON with these keys:
{
  "answer": "Detailed answer to the user's question",
  "weekly_insight": "Personalized weekly insight",
  "suggestions": [
    "Suggestion 1",
    "Suggestion 2",
    "Suggestion 3",
    "Suggestion 4",
    "Suggestion 5"
  ],
  "seven_day_plan": [
    "Day 1 action",
    "Day 2 action",
    "Day 3 action",
    "Day 4 action",
    "Day 5 action",
    "Day 6 action",
    "Day 7 action"
  ]
}
"""
                    },
                    {
                        "role": "user",
                        "content": json.dumps({
                            "user_question": question,
                            "user_activity_summary": summary,
                        }, ensure_ascii=False),
                    },
                ],
                temperature=0.7,
                max_tokens=1200,
                response_format={"type": "json_object"},
            )

            content = result.choices[0].message.content
            parsed = json.loads(content)

            ai_answer = parsed.get("answer")
            ai_suggestions = parsed.get("suggestions")
            ai_plan = parsed.get("seven_day_plan")

            if not isinstance(ai_answer, str) or not ai_answer.strip():
                raise ValueError("AI returned an empty answer.")

            if not isinstance(ai_suggestions, list) or len(ai_suggestions) < 5:
                raise ValueError("AI did not return five suggestions.")

            if not isinstance(ai_plan, list) or len(ai_plan) != 7:
                raise ValueError("AI did not return a seven-day plan.")

            answer = ai_answer.strip()
            suggestions = [
                str(item).strip()
                for item in ai_suggestions[:5]
            ]

            weekly_plan = [
                str(item).strip()
                for item in ai_plan
            ]

            if isinstance(parsed.get("weekly_insight"), str):
                insight = parsed["weekly_insight"].strip()
                if insight:
                    summary["weekly_insight"] = insight

            source = "groq"

        except Exception as exc:
            ai_error = str(exc)
            current_app.logger.exception(
                "EcoTrack AI Coach failed"
            )

    else:
        ai_error = "GROQ_API_KEY is not configured on the backend."

        current_app.logger.error(
            "EcoTrack AI Coach: GROQ_API_KEY is missing."
        )

    response = {
        "answer": answer,
        "source": source,
        "suggestions": suggestions,
        "seven_day_plan": weekly_plan,
        "daily_target_kg": summary["daily_target_kg"],
        "weekly_insight": summary["weekly_insight"],
        "weekly_total_kg": summary["weekly_total_kg"],
        "previous_week_total_kg": summary["previous_week_total_kg"],
        "weekly_change_percent": summary["weekly_change_percent"],
        "top_category": summary["top_category"],
    }

    if ai_error:
        response["ai_error"] = ai_error

    return jsonify(response)
