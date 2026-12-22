"""Personalized, explainable sustainability guidance built from logged estimates."""
from datetime import date, timedelta

BASE_SUGGESTIONS = [
    "Combine nearby errands into one trip when practical.",
    "Choose walking, cycling, public transport or a shared ride for suitable journeys.",
    "Plan meals and store food carefully to reduce avoidable food waste.",
    "Try a plant-forward meal when it suits your diet and preferences.",
    "Switch off unused lights and appliances; review electricity use where possible.",
]

def build_sustainability_summary(rows, monthly_budget):
    today = date.today()
    start = today - timedelta(days=6)
    previous_start = today - timedelta(days=13)
    previous_end = today - timedelta(days=7)
    categories, current_week, previous_week = {}, 0.0, 0.0
    for row in rows:
        try:
            kg = max(0.0, float(row.get("emissions_kg", 0)))
            day = date.fromisoformat(str(row.get("date", "")))
        except (TypeError, ValueError):
            continue
        category = str(row.get("category", "other"))
        categories[category] = categories.get(category, 0.0) + kg
        if start <= day <= today:
            current_week += kg
        elif previous_start <= day <= previous_end:
            previous_week += kg
    days_in_month = (date(today.year + (today.month == 12), 1 if today.month == 12 else today.month + 1, 1) - timedelta(days=1)).day
    daily_target = float(monthly_budget) / days_in_month if days_in_month else 0.0
    top_category = max(categories, key=categories.get) if categories else "transport"
    change = None if previous_week == 0 else round(((current_week - previous_week) / previous_week) * 100, 1)
    insight = (f"Your logged estimate for the last 7 days is {current_week:.2f} kg CO2e. "
               + (f"That is {abs(change):.1f}% {'higher' if change > 0 else 'lower'} than the previous 7 days." if change is not None
                  else "There is not enough previous-week data for a week-over-week comparison."))
    return {
        "daily_target_kg": round(daily_target, 2),
        "weekly_total_kg": round(current_week, 2),
        "previous_week_total_kg": round(previous_week, 2),
        "weekly_change_percent": change,
        "weekly_insight": insight,
        "top_category": top_category,
        "category_totals": {k: round(v, 2) for k, v in categories.items()},
    }

def build_seven_day_plan(top_category):
    plans = {
        "transport": [
            "Log today's journeys and distances.", "Combine two nearby errands into one trip.",
            "Use public transport or share a ride for one suitable journey.", "Walk or cycle for a short, safe trip if practical.",
            "Plan tomorrow's route to avoid unnecessary travel.", "Compare your logged transport choices this week.",
            "Choose one transport habit to repeat next week.",
        ],
        "food": [
            "Plan meals around food already at home.", "Store leftovers safely and use them for another meal.",
            "Try one plant-forward meal if suitable for you.", "Make a shopping list to avoid buying excess food.",
            "Use seasonal foods available locally where practical.", "Review food entries and note avoidable waste.",
            "Choose one food habit to continue next week.",
        ],
        "energy": [
            "Record today's electricity use if available.", "Switch off lights in empty rooms.",
            "Unplug or switch off idle devices where safe.", "Use daylight when practical.",
            "Run appliances with efficient loads when possible.", "Review your electricity entries for patterns.",
            "Choose one energy habit to repeat next week.",
        ],
    }
    return [{"day": f"Day {i+1}", "task": task} for i, task in enumerate(plans.get(top_category, plans["transport"]))]
