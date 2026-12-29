
# NANI AI Starter

A student MVP for a cultural knowledge archive and evidence explorer.
This is an educational prototype, not a medical advice or diagnosis system.

## Stack
- React + TypeScript + Vite
- Python + FastAPI
- SQLite + SQLAlchemy
- Search over curated practice/evidence records
- Optional LLM integration can be added after the evidence database is reviewed

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Backend: http://127.0.0.1:8000
Swagger API docs: http://127.0.0.1:8000/docs

### Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Frontend: http://localhost:5173

## Important
The included records are clearly labeled demonstration content. Replace them with reviewed research and consented cultural stories before public release or competition claims. Do not treat generated summaries as medical advice.
