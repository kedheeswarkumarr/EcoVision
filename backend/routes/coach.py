
from flask import Blueprint, request, jsonify, g, current_app
from auth import require_user
from firebase.firebase_config import list_activities, get_budget
from services.sustainability import (
    BASE_SUGGESTIONS,
    build_sustainability_summary,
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
        body.get("question") or
        "Create my personalized sustainability plan."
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

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv(
        "GROQ_MODEL",
        "llama-3.3-70b-versatile"
    )

    if not api_key:
        return jsonify({
            "source": "error",
            "error": "GROQ_API_KEY is missing from Render environment variables."
        }), 503

    try:
        client = Groq(api_key=api_key)

        result = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": """
You are EcoTrack's intelligent personal sustainability coach.

Your primary job is to answer the user's exact question.

RULES:
1. Understand the actual question before answering.
2. Give specific answers, not generic repeated responses.
3. Different questions must receive different relevant answers.
4. Use the user's activity summary to personalize advice.
5. If activity data is empty, still provide useful general advice.
6. Give practical examples suitable for everyday life in India.
7. Never invent measurements or environmental savings.
8. Be friendly, supportive and easy to understand.

Create five practical suggestions related to the question.

Create a seven-day action plan.
Every day must have a different, practical task.
The plan must be relevant to the user's question and activity data.

Return ONLY valid JSON in this format:

{
  "answer": "Detailed answer to the exact question",
  "weekly_insight": "Personalized sustainability insight",
  "suggestions": [
    "Suggestion 1",
    "Suggestion 2",
    "Suggestion 3",
    "Suggestion 4",
    "Suggestion 5"
  ],
  "seven_day_plan": [
    {
      "day": "Day 1",
      "task": "Action for day 1"
    },
    {
      "day": "Day 2",
      "task": "Action for day 2"
    },
    {
      "day": "Day 3",
      "task": "Action for day 3"
    },
    {
      "day": "Day 4",
      "task": "Action for day 4"
    },
    {
      "day": "Day 5",
      "task": "Action for day 5"
    },
    {
      "day": "Day 6",
      "task": "Action for day 6"
    },
    {
      "day": "Day 7",
      "task": "Action for day 7"
    }
  ]
}
"""
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "question": question,
                        "activity_summary": summary
                    }, ensure_ascii=False)
                }
            ],
            temperature=0.7,
            max_tokens=1600,
            response_format={"type": "json_object"}
        )

        content = result.choices[0].message.content

        if not content:
            raise ValueError("Groq returned an empty response.")

        parsed = json.loads(content)

        answer = parsed.get("answer")
        suggestions = parsed.get("suggestions")
        weekly_plan = parsed.get("seven_day_plan")

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("AI answer is missing.")

        if not isinstance(suggestions, list) or len(suggestions) != 5:
            raise ValueError("AI must return exactly five suggestions.")

        if not isinstance(weekly_plan, list) or len(weekly_plan) != 7:
            raise ValueError("AI must return seven daily tasks.")

        for item in weekly_plan:
            if not isinstance(item, dict):
                raise ValueError("Invalid seven-day plan format.")
            if not item.get("day") or not item.get("task"):
                raise ValueError("A daily plan task is incomplete.")

        weekly_insight = parsed.get("weekly_insight")

        current_app.logger.info(
            "EcoTrack AI Coach successfully generated an answer."
        )

        return jsonify({
            "answer": answer.strip(),
            "source": "groq",
            "suggestions": [
                str(item).strip() for item in suggestions
            ],
            "seven_day_plan": weekly_plan,
            "daily_target_kg": summary["daily_target_kg"],
            "weekly_insight": (
                weekly_insight.strip()
                if isinstance(weekly_insight, str) and weekly_insight.strip()
                else summary["weekly_insight"]
            ),
            "weekly_total_kg": summary["weekly_total_kg"],
            "previous_week_total_kg": summary["previous_week_total_kg"],
            "weekly_change_percent": summary["weekly_change_percent"],
            "top_category": summary["top_category"]
        })

    except Exception as exc:
        current_app.logger.exception(
            "EcoTrack AI Coach Groq request failed."
        )

        return jsonify({
            "source": "error",
            "error": str(exc),
            "answer": "The AI Coach could not generate a response. Please try again."
        }), 503
