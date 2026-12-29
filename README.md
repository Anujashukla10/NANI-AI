# NANI AI

Native Ancestral Knowledge Intelligence

A digital archive preserving Indian intergenerational cultural health
knowledge and connecting traditional claims with curated scientific
evidence, limitations, and safety information.

## Important

Educational and cultural archive only.
Not medical advice, diagnosis, or treatment guidance.

## Stack

- React
- TypeScript
- Vite
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Optional LLM API with retrieval-grounded prompting

## Backend setup

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload