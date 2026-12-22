from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from routes.auth import auth_bp
from routes.activities import activities_bp
from routes.dashboard import dashboard_bp
from routes.budget import budget_bp
from routes.recommendations import recommendations_bp
from routes.reports import reports_bp
from routes.coach import coach_bp
from routes.tasks import tasks_bp

app=Flask(__name__)
app.config.from_object(Config)
CORS(app, resources={r"/api/*":{"origins":Config.FRONTEND_ORIGIN}}, supports_credentials=False)
for bp in [auth_bp,activities_bp,dashboard_bp,budget_bp,recommendations_bp,reports_bp,coach_bp,tasks_bp]:
    app.register_blueprint(bp,url_prefix="/api")

@app.get("/api/health")
def health(): return jsonify({"status":"ok","app":"EcoTrack API"})

@app.errorhandler(404)
def missing(_): return jsonify({"error":"API endpoint not found"}),404

@app.errorhandler(500)
def server_error(_): return jsonify({"error":"Unexpected server error"}),500

if __name__=="__main__":
    app.run(host="127.0.0.1",port=Config.PORT,debug=Config.DEBUG)
