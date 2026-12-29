from sqlalchemy import (
    String, Text, Integer, Boolean,
    ForeignKey, DateTime
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone

from .database import Base


def now_utc():
    return datetime.now(timezone.utc)


class Practice(Base):
    __tablename__ = "practices"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(180), unique=True, index=True)
    practice_name: Mapped[str] = mapped_column(String(240), index=True)

    region_community: Mapped[str] = mapped_column(String(240), default="")
    language: Mapped[str] = mapped_column(String(120), default="")

    cultural_background: Mapped[str] = mapped_column(Text, default="")
    traditional_claim: Mapped[str] = mapped_column(Text, default="")
    ingredients: Mapped[str] = mapped_column(Text, default="")
    intended_traditional_use: Mapped[str] = mapped_column(Text, default="")

    evidence_summary: Mapped[str] = mapped_column(Text, default="")
    evidence_limitations: Mapped[str] = mapped_column(Text, default="")
    safety_concerns: Mapped[str] = mapped_column(Text, default="")

    evidence_classification: Mapped[str] = mapped_column(
        String(120), default="insufficient"
    )
    evidence_rationale: Mapped[str] = mapped_column(Text, default="")

    review_status: Mapped[str] = mapped_column(
        String(80), default="unreviewed"
    )
    reviewer: Mapped[str] = mapped_column(String(240), default="")
    story_consent: Mapped[str] = mapped_column(
        String(80), default="not_applicable"
    )

    demo_record: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc
    )

    evidence: Mapped[list["Evidence"]] = relationship(
        back_populates="practice",
        cascade="all, delete-orphan"
    )

    sources: Mapped[list["Source"]] = relationship(
        back_populates="practice",
        cascade="all, delete-orphan"
    )


class Evidence(Base):
    __tablename__ = "evidence"

    id: Mapped[int] = mapped_column(primary_key=True)

    practice_id: Mapped[int] = mapped_column(
        ForeignKey("practices.id"), index=True
    )

    summary: Mapped[str] = mapped_column(Text, default="")
    evidence_type: Mapped[str] = mapped_column(
        String(120), default="unspecified"
    )
    limitations: Mapped[str] = mapped_column(Text, default="")
    safety_notes: Mapped[str] = mapped_column(Text, default="")

    review_status: Mapped[str] = mapped_column(
        String(80), default="unreviewed"
    )
    reviewer: Mapped[str] = mapped_column(String(240), default="")

    practice: Mapped["Practice"] = relationship(
        back_populates="evidence"
    )


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True)

    practice_id: Mapped[int] = mapped_column(
        ForeignKey("practices.id"), index=True
    )

    title: Mapped[str] = mapped_column(String(500), default="")
    url: Mapped[str] = mapped_column(String(1000), default="")
    doi: Mapped[str] = mapped_column(String(300), default="")

    publication_year: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    source_type: Mapped[str] = mapped_column(
        String(120), default="research"
    )
    notes: Mapped[str] = mapped_column(Text, default="")
    verified: Mapped[bool] = mapped_column(Boolean, default=False)

    practice: Mapped["Practice"] = relationship(
        back_populates="sources"
    )


class Story(Base):
    __tablename__ = "stories"

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(String(240), default="")
    story_text: Mapped[str] = mapped_column(Text)

    region_community: Mapped[str] = mapped_column(String(240), default="")
    language: Mapped[str] = mapped_column(String(120), default="")

    contributor_name: Mapped[str] = mapped_column(
        String(240), default="anonymous"
    )

    consent_to_publish: Mapped[bool] = mapped_column(Boolean, default=False)
    consent_to_research_use: Mapped[bool] = mapped_column(Boolean, default=False)

    moderation_status: Mapped[str] = mapped_column(
        String(80), default="pending"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc
    )


class SurveyResult(Base):
    __tablename__ = "survey_results"

    id: Mapped[int] = mapped_column(primary_key=True)

    survey_name: Mapped[str] = mapped_column(String(240))
    question_or_metric: Mapped[str] = mapped_column(String(500))
    result_summary: Mapped[str] = mapped_column(Text, default="")

    participant_count: Mapped[int] = mapped_column(Integer, default=0)
    methodology: Mapped[str] = mapped_column(Text, default="")

    anonymized: Mapped[bool] = mapped_column(Boolean, default=True)
    collected_date: Mapped[str] = mapped_column(String(40), default="")
    demo_data: Mapped[bool] = mapped_column(Boolean, default=False)


class Evaluation(Base):
    __tablename__ = "evaluations"

    id: Mapped[int] = mapped_column(primary_key=True)

    question: Mapped[str] = mapped_column(Text)
    expected_source_ids: Mapped[str] = mapped_column(Text, default="")
    retrieved_source_ids: Mapped[str] = mapped_column(Text, default="")

    relevant_retrieved: Mapped[bool] = mapped_column(Boolean, default=False)
    citation_supported: Mapped[bool] = mapped_column(Boolean, default=False)
    abstained_appropriately: Mapped[bool] = mapped_column(Boolean, default=False)

    reviewer_notes: Mapped[str] = mapped_column(Text, default="")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc
    )