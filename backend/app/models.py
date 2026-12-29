from sqlalchemy import String,Text,Integer,Boolean,ForeignKey,DateTime,Float
from sqlalchemy.orm import Mapped,mapped_column,relationship
from datetime import datetime,timezone
from .database import Base
def utcnow():return datetime.now(timezone.utc)
class Practice(Base):
 __tablename__="practices"
 id:Mapped[int]=mapped_column(primary_key=True);slug:Mapped[str]=mapped_column(String(180),unique=True,index=True);practice_name:Mapped[str]=mapped_column(String(240),index=True)
 region_community:Mapped[str]=mapped_column(String(240),default="");language:Mapped[str]=mapped_column(String(120),default="");cultural_background:Mapped[str]=mapped_column(Text,default="")
 traditional_claim:Mapped[str]=mapped_column(Text,default="");ingredients:Mapped[str]=mapped_column(Text,default="");intended_traditional_use:Mapped[str]=mapped_column(Text,default="")
 evidence_summary:Mapped[str]=mapped_column(Text,default="");evidence_limitations:Mapped[str]=mapped_column(Text,default="");safety_concerns:Mapped[str]=mapped_column(Text,default="")
 evidence_classification:Mapped[str]=mapped_column(String(120),default="insufficient");evidence_rationale:Mapped[str]=mapped_column(Text,default="");review_status:Mapped[str]=mapped_column(String(80),default="unreviewed")
 reviewer:Mapped[str]=mapped_column(String(240),default="");story_consent:Mapped[str]=mapped_column(String(80),default="not_applicable");demo_record:Mapped[bool]=mapped_column(Boolean,default=False)
 sources:Mapped[list["Source"]]=relationship(back_populates="practice",cascade="all,delete-orphan");chunks:Mapped[list["KnowledgeChunk"]]=relationship(back_populates="practice",cascade="all,delete-orphan")
class Source(Base):
 __tablename__="sources"
 id:Mapped[int]=mapped_column(primary_key=True);practice_id:Mapped[int]=mapped_column(ForeignKey("practices.id"),index=True);title:Mapped[str]=mapped_column(String(500),default="")
 url:Mapped[str]=mapped_column(String(1000),default="");doi:Mapped[str]=mapped_column(String(300),default="");publication_year:Mapped[int|None]=mapped_column(Integer,nullable=True)
 source_type:Mapped[str]=mapped_column(String(120),default="research");notes:Mapped[str]=mapped_column(Text,default="");verified:Mapped[bool]=mapped_column(Boolean,default=False);practice:Mapped["Practice"] = relationship(back_populates="sources")
class KnowledgeChunk(Base):
 __tablename__="knowledge_chunks"
 id:Mapped[int]=mapped_column(primary_key=True);practice_id:Mapped[int]=mapped_column(ForeignKey("practices.id"),index=True);source_id:Mapped[int|None]=mapped_column(ForeignKey("sources.id"),nullable=True,index=True)
 chunk_index:Mapped[int]=mapped_column(Integer,default=0);text:Mapped[str]=mapped_column(Text);embedding_json:Mapped[str]=mapped_column(Text,default="");practice:Mapped["Practice"]=relationship(back_populates="chunks")
class Story(Base):
 __tablename__="stories"
 id:Mapped[int]=mapped_column(primary_key=True);title:Mapped[str]=mapped_column(String(240),default="");story_text:Mapped[str]=mapped_column(Text);region_community:Mapped[str]=mapped_column(String(240),default="")
 language:Mapped[str]=mapped_column(String(120),default="");contributor_name:Mapped[str]=mapped_column(String(240),default="anonymous");consent_to_publish:Mapped[bool]=mapped_column(Boolean,default=False)
 consent_to_research_use:Mapped[bool]=mapped_column(Boolean,default=False);moderation_status:Mapped[str]=mapped_column(String(80),default="pending");created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
class SurveyMetric(Base):
 __tablename__="survey_metrics"
 id:Mapped[int]=mapped_column(primary_key=True);name:Mapped[str]=mapped_column(String(240));value:Mapped[str]=mapped_column(Text,default="");participant_count:Mapped[int]=mapped_column(Integer,default=0)
 methodology:Mapped[str]=mapped_column(Text,default="");anonymized:Mapped[bool]=mapped_column(Boolean,default=True);demo_data:Mapped[bool]=mapped_column(Boolean,default=False)
class EvalCase(Base):
 __tablename__="eval_cases"
 id:Mapped[int]=mapped_column(primary_key=True);question:Mapped[str]=mapped_column(Text);expected_source_ids:Mapped[str]=mapped_column(Text,default="");expected_keywords:Mapped[str]=mapped_column(Text,default="");should_abstain:Mapped[bool]=mapped_column(Boolean,default=False)
