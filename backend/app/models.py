
from sqlalchemy import Column, Integer, String, Text, Boolean
from .database import Base

class Practice(Base):
    __tablename__ = "practices"
    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    region = Column(String(100), default="Not specified")
    language = Column(String(100), default="Not specified")
    cultural_context = Column(Text, default="")
    traditional_claim = Column(Text, default="")
    ingredients = Column(Text, default="")
    evidence_summary = Column(Text, default="Evidence not yet reviewed.")
    evidence_level = Column(String(100), default="Not assessed")
    limitations = Column(Text, default="")
    safety_notes = Column(Text, default="Safety review pending.")
    sources_json = Column(Text, default="[]")
    review_status = Column(String(100), default="Demo - not medically reviewed")
    story_consent = Column(Boolean, default=False)
