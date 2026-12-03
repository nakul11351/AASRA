# AASRA

AASRA is an emergency medical logistics and response prototype. The repository includes a React and TypeScript web app, a FastAPI API, and C++ examples for emergency queueing, ambulance allocation, and route calculation. It is still under development and should not be treated as a production emergency service.

## Run locally

You need Node.js, Python 3.10 or newer, and a reachable MongoDB database.

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` with your MongoDB connection string and a private JWT secret, then start the API:

```bash
uvicorn app.main:app --reload
```

The API uses `http://localhost:8000` by default. Its health endpoint is `http://localhost:8000/health` and its API docs are at `http://localhost:8000/docs`.

### Frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`. The frontend uses `VITE_API_URL` when set and otherwise calls `http://localhost:8000`.

## Patient sign-in flow

Signing up creates a login account. The separate **Medical Profile** collects age, phone, optional blood group, and location so responders have useful information during an emergency. Patients need to save that profile before they can submit an emergency request. The profile can be reviewed and updated from the patient dashboard.

## Current scope

The app includes account signup and login, role-based dashboards, patient profiles, emergency requests, and additional logistics and dispatch API modules. This is a prototype: operational workflows, deployment, monitoring, and emergency-service readiness still need review before real-world use.
