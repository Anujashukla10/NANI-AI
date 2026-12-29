
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from .database import Base, engine, SessionLocal
from .models import Practice
from .schemas import PracticeOut, AskIn
from .seed import seed_if_empty

Base.metadata.create_all(bind=engine)
app = FastAPI(title="NANI AI API", version="0.1.0",
              description="Cultural knowledge archive and evidence explorer. Educational prototype only.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        seed_if_empty(db)
        yield db
    finally:
        db.close()

@app.get("/api/health")
def health():
    return {"status": "ok", "project": "NANI AI", "mode": "educational prototype"}

@app.get("/api/practices", response_model=list[PracticeOut])
def list_practices(q: str = "", db: Session = Depends(get_db)):
    query = db.query(Practice)
    if q.strip():
        term = f"%{q.strip()}%"
        query = query.filter(or_(
            Practice.name.ilike(term),
            Practice.region.ilike(term),
            Practice.ingredients.ilike(term),
            Practice.cultural_context.ilike(term),
            Practice.traditional_claim.ilike(term),
        ))
    return query.order_by(Practice.name).all()

@app.get("/api/practices/{slug}", response_model=PracticeOut)
def get_practice(slug: str, db: Session = Depends(get_db)):
    item = db.query(Practice).filter(Practice.slug == slug).first()
    if not item:
        raise HTTPException(status_code=404, detail="Practice not found")
    return item

@app.post("/api/ask")
def ask_evidence(payload: AskIn, db: Session = Depends(get_db)):
    # Safe first version: retrieve curated records and return their stored content.
    # Add an LLM only after medical review and citation-grounding tests.
    question = payload.question.strip()
    if len(question) < 3:
        raise HTTPException(status_code=400, detail="Please enter a longer question.")
    records = db.query(Practice).filter(or_(
        Practice.name.ilike(f"%{question}%"),
        Practice.ingredients.ilike(f"%{question}%"),
        Practice.traditional_claim.ilike(f"%{question}%"),
        Practice.cultural_context.ilike(f"%{question}%"),
    )).limit(3).all()
    if not records:
        records = db.query(Practice).limit(2).all()
    return {
        "question": question,
        "answer": "This prototype retrieves archive records only. It does not diagnose, recommend treatment, or establish whether a practice works. Review the evidence, limitations, and safety fields below; ask a qualified healthcare professional about personal medical decisions.",
        "matches": [
            {
                "name": r.name,
                "claim": r.traditional_claim,
                "evidence": r.evidence_summary,
                "evidence_level": r.evidence_level,
                "limitations": r.limitations,
                "safety": r.safety_notes,
                "sources": r.sources_json,
                "review_status": r.review_status,
            } for r in records
        ],
        "mode": "retrieval-only demo; no generated medical answer"
    }
