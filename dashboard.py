from flask import Blueprint,jsonify,g
from auth import require_user
from firebase.firebase_config import list_activities,get_budget
from datetime import date,timedelta
from collections import defaultdict
from services.sustainability import build_sustainability_summary

dashboard_bp=Blueprint("dashboard",__name__)
@dashboard_bp.get("/dashboard")
@require_user
def dashboard():
    rows=list_activities(g.user_id);today=date.today();today_s=today.isoformat();month=today.strftime("%Y-%m")
    categories=defaultdict(float);daily=defaultdict(float);today_total=month_total=0;active=set()
    for r in rows:
        day=r.get("date",today_s);kg=float(r.get("emissions_kg",0));categories[r.get("category","other")]+=kg;daily[day]+=kg
        if day==today_s:today_total+=kg
        if day.startswith(month):month_total+=kg
        active.add(day)
    history=[{"day":(today-timedelta(days=i)).strftime("%a"),"kg":round(daily[(today-timedelta(days=i)).isoformat()],2)} for i in range(6,-1,-1)]
    budget=float(get_budget(g.user_id))
    insights=build_sustainability_summary(rows,budget)
    return jsonify({"today_kg":round(today_total,2),"month_kg":round(month_total,2),"activity_count":len(rows),"active_days":len(active),"monthly_budget_kg":budget,"by_category":{k:round(v,2) for k,v in categories.items()},"history":history,**insights})
