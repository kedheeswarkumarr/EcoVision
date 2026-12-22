# EcoTrack — Full-Stack Sustainability Tracker

A full-stack learning project for recording transportation, food and household-energy activities; estimating CO₂e; viewing trends and budgets; earning badges; and requesting AI sustainability suggestions.

## Technology
- React + Vite + Tailwind CSS + Recharts
- Python + Flask REST API
- Firebase Authentication (email/password) and Cloud Firestore
- Groq API for optional AI recommendations
- Carbon Interface API adapter (optional; local factor calculator remains available)

## Requirements
- Node.js 18 or newer
- Python 3.10 or newer
- A Firebase project (for sign-in and cloud data)
- Optional Groq and Carbon Interface API keys

## 1. Firebase setup
1. Create a Firebase project at https://console.firebase.google.com/.
2. Enable **Authentication → Sign-in method → Email/Password**.
3. Create a **Cloud Firestore** database.
4. In Project settings → General → Your apps, register a Web app and copy its config values into `frontend/.env` (see `.env.example`).
5. In Project settings → Service accounts, generate a private key and save it as `backend/serviceAccountKey.json`.
6. Keep the service-account JSON private. Never upload it to GitHub.
7. Firestore security rules should deny direct client access because this project accesses user data through the Flask API after verifying Firebase ID tokens. Example restrictive rules:
   ```
   rules_version = '2';
   service cloud.firestore {
     match /databases/{database}/documents {
       match /{document=**} { allow read, write: if false; }
     }
   }
   ```

## 2. Start the backend (Windows PowerShell)
```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```
API health check: http://localhost:5000/api/health

If Firebase credentials are not configured, the API runs in local SQLite demo mode. Demo mode uses a local development identity and is not suitable for production. Cloud mode requires Firebase credentials and a valid Firebase ID token.

## 3. Start the frontend
Open a second terminal:
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Open the Vite URL, normally http://localhost:5173.

## 4. Configure optional AI
Add `GROQ_API_KEY` to `backend/.env`. The key stays on the server. The AI endpoint sends only the signed-in user's aggregate activity summary and asks for practical, non-judgmental suggestions. If no key is configured, the UI displays built-in suggestions.

## 5. Carbon estimates
The app includes clearly labelled illustrative factors so the application works immediately in demo mode. They are not official, universal or scientifically validated values. Replace the factors in `backend/services/carbon_calculator.py` with sourced, region-appropriate values before presenting results as research-grade estimates. The Carbon Interface adapter is optional and must be configured using the API schema and activity types available to your account. Do not assume every activity is supported.

## Included features
- Firebase email/password registration and login
- Authenticated Flask API (Firebase token verification in cloud mode)
- Transport, food and electricity activity logging
- CO₂e calculation and category breakdown
- Dashboard with daily/monthly totals and seven-day chart
- Custom monthly carbon budget
- Activity history and delete action
- AI sustainability suggestions (Groq, with safe local fallback)
- Achievement badges
- CSV report download
- Responsive layout

## Notes and limitations
- The project is a substantial educational implementation, not a certified carbon-accounting product.
- A Firebase project, web config and service-account key are external setup requirements; no credentials are bundled.
- SQLite fallback is for local development only. It is not a cloud database and its demo user is shared on that machine.
- Configure HTTPS, secure secrets, rate limiting, backups, monitoring, privacy notice, data deletion and production security before public deployment.


## EcoTrack 2.0 additions

This upgrade preserves the existing project and adds:
- AI Coach page with a Flask `/api/coach` endpoint. It uses Groq when `GROQ_API_KEY` is configured and a fallback response otherwise.
- Goals & Insights page using the saved monthly budget, activity totals, active-day count, and earned badges.
- New navigation and responsive coach form styling.

### Run
Backend from `backend`: `python app.py`
Frontend from `frontend`: `npm run dev`

### Optional AI setup
Copy `backend/.env.example` to `backend/.env` and add your own `GROQ_API_KEY`. Never share or commit the key. Restart Flask after changing environment variables.

### Limitations
Carbon figures use illustrative factors and are estimates, not audited measurements. Firebase cloud auth/storage require your own Firebase configuration; otherwise the app uses a local single-user demo store. The coach's live AI mode requires a valid Groq key and internet access. Challenge progress is based on logged activity dates, not verified real-world actions.
