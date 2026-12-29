
from sqlalchemy.orm import Session
from .models import Practice

# DEMO ONLY: These entries illustrate the schema and are not medical guidance.
# Replace with culturally documented material and medical-student reviewed evidence.
DEMO = [
    dict(
        slug="turmeric-milk-demo",
        name="Turmeric milk (demo archive entry)",
        region="Example: South Asia",
        language="Example: Hindi / English",
        cultural_context="A demonstration record for a family food tradition. Replace this with an interview/story gathered with permission.",
        traditional_claim="Some families traditionally use this drink during seasonal illness. This is a cultural claim, not a treatment recommendation.",
        ingredients="Milk; turmeric (example record only)",
        evidence_summary="No evidence summary has been reviewed for this demonstration entry.",
        evidence_level="Not assessed",
        limitations="This placeholder does not assess effectiveness. Research must be reviewed by the medical team.",
        safety_notes="Safety review pending. Food ingredients can cause allergies or be unsuitable for some people. Do not use this entry to make treatment decisions.",
        sources_json="[]",
        review_status="DEMO - NOT MEDICALLY REVIEWED",
        story_consent=False,
    ),
    dict(
        slug="family-food-tradition-demo",
        name="Family food and wellness tradition (demo)",
        region="Community to be documented",
        language="Language to be documented",
        cultural_context="Placeholder for an intergenerational story, to be replaced by a consented community account.",
        traditional_claim="Claim not yet collected.",
        ingredients="Not applicable",
        evidence_summary="No scientific review completed.",
        evidence_level="Not assessed",
        limitations="This record is a template only.",
        safety_notes="No safety assessment completed.",
        sources_json="[]",
        review_status="DEMO - NOT MEDICALLY REVIEWED",
        story_consent=False,
    )
]

def seed_if_empty(db: Session):
    if db.query(Practice).count() == 0:
        for item in DEMO:
            db.add(Practice(**item))
        db.commit()
