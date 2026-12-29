# NANI AI v3 — Computer Engineering Workstream

This is a complete student-MVP engineering scaffold for NANI AI: a cultural knowledge archive, evidence retrieval/RAG prototype, source ingestion, reliability evaluation structure, privacy/consent-aware stories, and deployment/CI tooling. It is designed to accept the medical student's reviewed research and the economics student's real survey data later.

## Included
- React + TypeScript + Vite UI
- FastAPI REST backend, SQLAlchemy relational schema, SQLite local / PostgreSQL via DATABASE_URL
- Practice/source/evidence/story/survey/chunk/evaluation data models
- Admin-key protected CSV import and document chunk ingestion
- Search/retrieval and optional semantic embeddings
- Optional OpenAI grounded generation; retrieved source context and citations are returned separately
- Explicit insufficient evidence abstention and educational-only disclaimer
- Evaluation cases, Precision@5 / Recall@5 retrieval metrics, human-review fields
- Story consent and pending moderation flow
- pytest API tests, Docker, docker-compose, GitHub Actions CI
- Architecture, data contract, evaluation, deployment/security documentation

**Safety boundary:** Educational cultural archive only—not medical advice, diagnosis, or treatment. Demo data is unreviewed. The LLM can still hallucinate; human medical review and a real benchmark are necessary before public claims.

## Run (Windows PowerShell)
```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m app.seed
uvicorn app.main:app --reload
```
API http://127.0.0.1:8000 ; Swagger http://127.0.0.1:8000/docs
Second terminal:
```powershell
cd frontend
npm install
npm run dev
```
Website http://localhost:5173

## Optional semantic retrieval
```powershell
cd backend
pip install -r requirements-embeddings.txt
```
Set `USE_EMBEDDINGS=true` in `.env`. First use downloads a multilingual SentenceTransformer model and may take time. Default lexical retrieval works without it.

## Admin routes
Set `NANI_ADMIN_KEY` in backend `.env`. Send `X-Admin-Key` header:
- POST `/api/admin/import/practices` (CSV multipart)
- POST `/api/admin/ingest/text` (JSON document to chunk/index)
- GET `/api/admin/stories` and POST `/api/admin/approve-story/{id}`
- POST `/api/admin/evaluation/cases`
- POST `/api/admin/evaluation/run`

## CSV/data contract
Use `data/practices_template.csv`; the importer supports one primary source per row. Add additional sources through API or extend importer. Sources are never marked verified automatically. Practice IDs are assigned by database.

## Test and build
```powershell
cd backend
pytest
```
Frontend build:
```powershell
cd frontend
npm install
npm run build
```
Docker from project root: `docker compose up --build`

## GitHub update from your existing linked folder
1. Extract this ZIP into a separate folder.
2. Back up your existing repo folder.
3. Copy the contents into the existing linked repo folder. Do NOT copy/delete `.git`.
4. In that existing folder run `git status`, `git add .`, `git commit -m "Complete NANI AI computer engineering MVP"`, `git push`.
5. Check `git remote -v` and `git branch --show-current` if push errors.

Never commit `.env`, API keys, private stories, or identifiable survey records.

## Still requires your real-world actions
Run and test in your environment; integrate the medical student's actual reviewed records; build and human-score 30–50 benchmark questions; review consent/privacy with your team; configure a hosting provider and deploy; verify source claims and safety content. This package provides the engineering foundation, not a claim of medically validated AI or successful deployment.
