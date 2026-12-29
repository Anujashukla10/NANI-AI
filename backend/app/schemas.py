
from pydantic import BaseModel, ConfigDict

class PracticeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    slug: str
    name: str
    region: str
    language: str
    cultural_context: str
    traditional_claim: str
    ingredients: str
    evidence_summary: str
    evidence_level: str
    limitations: str
    safety_notes: str
    sources_json: str
    review_status: str
    story_consent: bool

class AskIn(BaseModel):
    question: str
