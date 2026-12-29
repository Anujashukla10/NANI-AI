from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from slugify import slugify

import csv
import io
import os

from .database import Base, engine, get_db
from . import models, schemas
from .retrieval import retrieve, record_payload, DISCLAIMER

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="NANI AI API",
    description=(
        "Cultural knowledge archive and evidence explorer. "
        "Educational prototype only."
    ),
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv(
        "CORS_ORIGINS", "http://localhost:5173"
    ).split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "app": "NANI AI",
        "version": "0.2.0",
    }


@app.get("/api/practices")
def list_practices(
    q: str = "",
    region: str = "",
    language: str = "",
    review_status: str = "",
    db: Session = Depends(get_db),
):
    query = db.query(models.Practice)

    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                models.Practice.practice_name.ilike(like),
                models.Practice.ingredients.ilike(like),
                models.Practice.region_community.ilike(like),
                models.Practice.cultural_background.ilike(like),
            )
        )

    if region:
        query = query.filter(
            models.Practice.region_community.ilike(f"%{region}%")
        )

    if language:
        query = query.filter(
            models.Practice.language.ilike(f"%{language}%")
        )

    if review_status:
        query = query.filter(
            models.Practice.review_status == review_status
        )

    rows = query.order_by(models.Practice.practice_name).all()

    return {
        "count": len(rows),
        "items": [record_payload(p) for p in rows],
    }


@app.get("/api/practices/{practice_id}")
def get_practice(
    practice_id: int,
    db: Session = Depends(get_db),
):
    practice = db.get(models.Practice, practice_id)

    if not practice:
        raise HTTPException(404, "Practice not found")

    return record_payload(practice)


@app.post("/api/admin/import/practices")
async def import_practices(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Upload a CSV file")

    content = (await file.read()).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))

    required = {"practice_name", "traditional_claim"}

    if not reader.fieldnames or not required.issubset(
        set(reader.fieldnames)
    ):
        raise HTTPException(
            400,
            f"CSV must include columns: {sorted(required)}",
        )

    created = 0
    updated = 0
    errors = []

    for row_number, row in enumerate(reader, start=2):
        name = (row.get("practice_name") or "").strip()

        if not name:
            errors.append({
                "row": row_number,
                "error": "practice_name is blank",
            })
            continue

        slug = slugify(name)

        practice = (
            db.query(models.Practice)
            .filter_by(slug=slug)
            .first()
        )

        is_new = practice is None

        if is_new:
            practice = models.Practice(
                slug=slug,
                practice_name=name,
            )
            db.add(practice)

        fields = [
            "region_community",
            "language",
            "cultural_background",
            "traditional_claim",
            "ingredients",
            "intended_traditional_use",
            "evidence_summary",
            "evidence_limitations",
            "safety_concerns",
            "evidence_classification",
            "evidence_rationale",
            "review_status",
            "reviewer",
            "story_consent",
        ]

        for field in fields:
            if row.get(field) is not None:
                setattr(
                    practice,
                    field,
                    row.get(field, "").strip(),
                )

        practice.review_status = (
            practice.review_status or "unreviewed"
        )

        db.flush()

        if is_new:
            created += 1
        else:
            updated += 1

        source_title = (row.get("source_title") or "").strip()

        if source_title:
            source = models.Source(
                practice_id=practice.id,
                title=source_title,
                url=(row.get("source_url") or "").strip(),
                doi=(row.get("source_doi") or "").strip(),
                publication_year=(
                    int(row["source_year"])
                    if (row.get("source_year") or "").isdigit()
                    else None
                ),
                verified=False,
            )

            db.add(source)

    db.commit()

    return {
        "created": created,
        "updated": updated,
        "errors": errors,
        "message": (
            "Imported. Sources remain unverified unless reviewed."
        ),
    }


@app.post("/api/sources")
def add_source(
    data: schemas.SourceIn,
    db: Session = Depends(get_db),
):
    if not db.get(models.Practice, data.practice_id):
        raise HTTPException(404, "Practice not found")

    source = models.Source(**data.model_dump())

    db.add(source)
    db.commit()
    db.refresh(source)

    return {
        "id": source.id,
        "verified": source.verified,
    }


@app.post("/api/stories")
def submit_story(
    data: schemas.StoryIn,
    db: Session = Depends(get_db),
):
    story = models.Story(
        **data.model_dump(),
        moderation_status="pending",
    )

    db.add(story)
    db.commit()
    db.refresh(story)

    return {
        "id": story.id,
        "moderation_status": story.moderation_status,
        "message": (
            "Received for moderation. "
            "It is not public automatically."
        ),
    }


@app.get("/api/stories")
def list_stories(db: Session = Depends(get_db)):
    rows = (
        db.query(models.Story)
        .order_by(models.Story.id.desc())
        .limit(100)
        .all()
    )

    return [
        {
            "id": story.id,
            "title": story.title,
            "story_text": story.story_text,
            "region_community": story.region_community,
            "language": story.language,
            "consent_to_publish": story.consent_to_publish,
            "moderation_status": story.moderation_status,
        }
        for story in rows
    ]


@app.post("/api/ask")
def ask(
    data: schemas.AskIn,
    db: Session = Depends(get_db),
):
    records = retrieve(db, data.question)

    if not records:
        return {
            "answer": (
                "I couldn't find a relevant reviewed archive record. "
                "I won't infer a medical answer without supporting material."
            ),
            "retrieved": [],
            "sources": [],
            "disclaimer": DISCLAIMER,
            "mode": "retrieval-only",
            "insufficient_evidence": True,
        }

    payload = [record_payload(p) for p in records]

    answer = (
        "Retrieved archive records are shown below. "
        "Traditional claims are cultural documentation, not proof "
        "of medical effectiveness. Review evidence summaries, "
        "limitations, safety notes, and source verification status "
        "before drawing conclusions."
    )

    mode = "retrieval-only"

    api_key = os.getenv("OPENAI_API_KEY")

    if api_key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=api_key)

            system_prompt = (
                "You are an educational cultural research assistant, "
                "not a clinician. Use ONLY the supplied database records. "
                "Separate traditional claims from scientific evidence. "
                "Never diagnose, prescribe, recommend treatment, or "
                "suggest medication changes. Do not invent facts or "
                "citations. If records do not support an answer, clearly "
                "say evidence is insufficient. Cite only source titles "
                "and IDs that are actually supplied. Explain uncertainty "
                "and safety caveats.\\n\\nRECORDS:\\n"
                + str(payload)
            )

            completion = client.chat.completions.create(
                model=os.getenv(
                    "OPENAI_MODEL",
                    "gpt-4o-mini",
                ),
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": data.question,
                    },
                ],
                temperature=0.1,
            )

            answer = (
                completion.choices[0].message.content
                or answer
            )

            mode = "retrieval+LLM (review required)"

        except Exception:
            answer += (
                "\\n\\nLLM generation failed; "
                "showing retrieval results only."
            )

    return {
        "answer": answer,
        "retrieved": payload,
        "sources": [
            source
            for practice in payload
            for source in practice["sources"]
        ],
        "disclaimer": DISCLAIMER,
        "mode": mode,
        "insufficient_evidence": False,
    }


@app.get("/api/impact/summary")
def impact_summary(db: Session = Depends(get_db)):
    practice_count = db.query(models.Practice).count()

    reviewed_count = (
        db.query(models.Practice)
        .filter(
            models.Practice.review_status == "reviewed"
        )
        .count()
    )

    approved_stories = (
        db.query(models.Story)
        .filter(
            models.Story.moderation_status == "approved",
            models.Story.consent_to_publish == True,
        )
        .count()
    )

    survey_count = db.query(models.SurveyResult).count()

    region_count = (
        db.query(models.Practice.region_community)
        .distinct()
        .count()
    )

    language_count = (
        db.query(models.Practice.language)
        .distinct()
        .count()
    )

    return {
        "practice_count": practice_count,
        "reviewed_practice_count": reviewed_count,
        "approved_public_stories": approved_stories,
        "survey_metrics_count": survey_count,
        "region_entries": region_count,
        "language_entries": language_count,
        "note": (
            "Counts are database records, not proof of community impact. "
            "Demo/unreviewed records must be disclosed."
        ),
    }


@app.post("/api/impact/survey-results")
def add_survey_result(
    data: schemas.SurveyIn,
    db: Session = Depends(get_db),
):
    item = models.SurveyResult(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)

    return {"id": item.id}


@app.get("/api/impact/survey-results")
def list_survey_results(db: Session = Depends(get_db)):
    rows = (
        db.query(models.SurveyResult)
        .order_by(models.SurveyResult.id.desc())
        .all()
    )

    return [
        {
            "id": item.id,
            "survey_name": item.survey_name,
            "question_or_metric": item.question_or_metric,
            "result_summary": item.result_summary,
            "participant_count": item.participant_count,
            "methodology": item.methodology,
            "anonymized": item.anonymized,
            "collected_date": item.collected_date,
            "demo_data": item.demo_data,
        }
        for item in rows
    ]


@app.post("/api/evaluations/run")
def run_evaluation(db: Session = Depends(get_db)):
    cases = [
        ("tulsi traditional knowledge", ["tulsi"]),
        ("turmeric cultural archive", ["turmeric"]),
        ("question with no known record xyznotfound", []),
    ]

    results = []

    for question, expected in cases:
        retrieved = retrieve(db, question)

        if expected:
            matched = any(
                any(
                    token in practice.practice_name.lower()
                    for token in expected
                )
                for practice in retrieved
            )
        else:
            matched = not retrieved

        results.append({
            "question": question,
            "retrieved_count": len(retrieved),
            "basic_match": matched,
        })

    pass_rate = (
        sum(result["basic_match"] for result in results)
        / len(results)
    )

    return {
        "results": results,
        "pass_rate": pass_rate,
        "warning": (
            "Smoke tests only; not a validated clinical, "
            "scientific, or AI safety benchmark."
        ),
    }


@app.get("/api/evaluations")
def get_evaluations(db: Session = Depends(get_db)):
    rows = db.query(models.Evaluation).all()

    return [
        {
            "id": item.id,
            "question": item.question,
            "expected_source_ids": item.expected_source_ids,
            "retrieved_source_ids": item.retrieved_source_ids,
            "relevant_retrieved": item.relevant_retrieved,
            "citation_supported": item.citation_supported,
            "abstained_appropriately": item.abstained_appropriately,
            "reviewer_notes": item.reviewer_notes,
        }
        for item in rows
    ]


@app.post("/api/evaluations")
def save_evaluation(
    data: schemas.EvaluationIn,
    db: Session = Depends(get_db),
):
    item = models.Evaluation(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)

    return {"id": item.id}