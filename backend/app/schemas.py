from pydantic import BaseModel,Field
class AskIn(BaseModel):question:str=Field(min_length=3,max_length=1500)
class StoryIn(BaseModel):
 title:str="";story_text:str=Field(min_length=20,max_length=12000);region_community:str="";language:str="";contributor_name:str="anonymous";consent_to_publish:bool=False;consent_to_research_use:bool=False
class IngestIn(BaseModel):practice_id:int;title:str;text:str=Field(min_length=40,max_length=100000);source_id:int|None=None
class SurveyIn(BaseModel):name:str;value:str;participant_count:int=Field(ge=0);methodology:str="";anonymized:bool=True;demo_data:bool=False
class EvalIn(BaseModel):question:str;expected_source_ids:str="";expected_keywords:str="";should_abstain:bool=False
class ApprovalIn(BaseModel):approved:bool
