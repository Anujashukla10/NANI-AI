from pydantic import BaseModel, Field
from typing import Optional


class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=1200)


class StoryIn(BaseModel):
    title: str = Field(default="", max_length=240)
    story_text: str = Field(min_length=20, max_length=12000)

    region_community: str = Field(default="", max_length=240)
    language: str = Field(default="", max_length=120)
    contributor_name: str = Field(default="anonymous", max_length=240)

    consent_to_publish: bool = False
    consent_to_research_use: bool = False


class SurveyIn(BaseModel):
    survey_name: str
    question_or_metric: str
    result_summary: str

    participant_count: int = Field(ge=0)
    methodology: str = ""

    anonymized: bool = True
    collected_date: str = ""
    demo_data: bool = False


class SourceIn(BaseModel):
    practice_id: int
    title: str

    url: str = ""
    doi: str = ""
    publication_year: Optional[int] = None

    source_type: str = "research"
    notes: str = ""
    verified: bool = False


class EvaluationIn(BaseModel):
    question: str
    expected_source_ids: str = ""
    retrieved_source_ids: str = ""

    relevant_retrieved: bool = False
    citation_supported: bool = False
    abstained_appropriately: bool = False

    reviewer_notes: str = ""