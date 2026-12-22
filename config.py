import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    DEBUG = os.getenv("FLASK_DEBUG","false").lower()=="true"
    PORT = int(os.getenv("PORT","5000"))
    FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN","http://localhost:5173")
    FIREBASE_CREDENTIALS_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH","serviceAccountKey.json")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY","")
    GROQ_MODEL = os.getenv("GROQ_MODEL","llama-3.3-70b-versatile")
    CARBON_INTERFACE_API_KEY = os.getenv("CARBON_INTERFACE_API_KEY","")
    USE_CARBON_INTERFACE = os.getenv("USE_CARBON_INTERFACE","false").lower()=="true"
