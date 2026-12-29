from .database import Base, engine, SessionLocal
from .models import Practice

Base.metadata.create_all(bind=engine)

db = SessionLocal()

samples = [
    {
        "slug": "demo-turmeric-milk",
        "practice_name": "Turmeric milk (demo archive entry)",
        "region_community": "Example: South Asia",
        "language": "Example: Hindi / English",
        "cultural_background": (
            "Demo placeholder. Replace with documented cultural "
            "context and community-approved story."
        ),
        "traditional_claim": (
            "Some families traditionally use this drink during "
            "seasonal illness. This is a cultural claim, not a "
            "treatment recommendation."
        ),
        "ingredients": "Turmeric; milk (demo)",
        "intended_traditional_use": (
            "Documented as a family tradition; details require research."
        ),
        "evidence_summary": (
            "No evidence summary has been reviewed for this demo entry."
        ),
        "evidence_limitations": (
            "This placeholder does not assess effectiveness. "
            "Medical evidence must be researched and reviewed."
        ),
        "safety_concerns": (
            "Safety review pending. Food ingredients may cause "
            "allergies or be unsuitable for some people."
        ),
        "evidence_classification": "insufficient",
        "evidence_rationale": "Demo entry without reviewed sources.",
        "review_status": "unreviewed",
        "reviewer": "",
        "story_consent": "not_applicable",
        "demo_record": True,
    },
    {
        "slug": "demo-family-food-wellness",
        "practice_name": "Family food and wellness tradition (demo)",
        "region_community": "To be documented",
        "language": "To be documented",
        "cultural_background": (
            "Demo placeholder for an intergenerational story."
        ),
        "traditional_claim": "No health claim documented.",
        "ingredients": "To be documented",
        "intended_traditional_use": "To be documented",
        "evidence_summary": "No scientific evidence reviewed.",
        "evidence_limitations": "Placeholder only.",
        "safety_concerns": "No safety review.",
        "evidence_classification": "insufficient",
        "evidence_rationale": "Demo record.",
        "review_status": "unreviewed",
        "reviewer": "",
        "story_consent": "not_applicable",
        "demo_record": True,
    },
]

for sample in samples:
    exists = (
        db.query(Practice)
        .filter_by(slug=sample["slug"])
        .first()
    )

    if not exists:
        db.add(Practice(**sample))

db.commit()
db.close()

print("NANI AI demo records seeded.")