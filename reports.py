from flask import Blueprint,Response,g
from auth import require_user
from firebase.firebase_config import list_activities
import csv,io
reports_bp=Blueprint("reports",__name__)
@reports_bp.get("/reports/export")
@require_user
def export():
    out=io.StringIO();writer=csv.writer(out)
    writer.writerow(["Date","Category","Activity","Quantity","Unit","Estimated emissions (kg CO2e)"])
    for r in list_activities(g.user_id):writer.writerow([r.get("date"),r.get("category"),r.get("activity"),r.get("quantity"),r.get("unit"),r.get("emissions_kg")])
    return Response(out.getvalue(),mimetype="text/csv",headers={"Content-Disposition":"attachment; filename=ecotrack-report.csv"})
