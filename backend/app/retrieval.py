from sqlalchemy.orm import Session
from sqlalchemy import or_

from .models import Practice

DISCLAIMER = (
    "Educational cultural archive only. Not medical advice, "
    "diagnosis, or treatment guidance."
)


def retrieve(db: Session, question: str, limit: int = 5):
    terms = [
        term.strip().lower()
        for term in question.split()
        if len(term.strip()) > 2
    ][:10]

    if not terms:
        return []

    conditions = []

    for term in terms:
        like = f"%{term}%"

        conditions.append(
            or_(
                Practice.practice_name.ilike(like),
                Practice.region_community.ilike(like),
                Practice.cultural_background.ilike(like),
                Practice.traditional_claim.ilike(like),
                Practice.ingredients.ilike(like),
                Practice.evidence_summary.ilike(like),
            )
        )

    records = (
        db.query(Practice)
        .filter(or_(*conditions))
        .limit(limit)
        .all()
    )

    return records


def record_payload(p):
    return {
        "practice_id": p.id,
        "practice_name": p.practice_name,
        "region_community": p.region_community,
        "language": p.language,
        "cultural_background": p.cultural_background,
        "traditional_claim": p.traditional_claim,
        "ingredients": p.ingredients,
        "intended_traditional_use": p.intended_traditional_use,
        "evidence_summary": p.evidence_summary,
        "evidence_limitations": p.evidence_limitations,
        "safety_concerns": p.safety_concerns,
        "evidence_classification": p.evidence_classification,
        "evidence_rationale": p.evidence_rationale,
        "review_status": p.review_status,
        "demo_record": p.demo_record,
        "sources": [
            {
                "id": s.id,
                "title": s.title,
                "url": s.url,
                "doi": s.doi,
                "publication_year": s.publication_year,
                "verified": s.verified,
            }
            for s in p.sources
        ],
    }