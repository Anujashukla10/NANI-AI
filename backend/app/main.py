from fastapi import FastAPI,Depends,HTTPException,UploadFile,File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from slugify import slugify
import csv,io,time
from .database import Base,engine,get_db
from . import models,schemas
from .auth import require_admin
from .rag import ingest,answer
from .config import CORS_ORIGINS
Base.metadata.create_all(bind=engine)
app=FastAPI(title="NANI AI API",version="0.3.0",description="Cultural knowledge archive and evidence retrieval; educational prototype only.")
app.add_middleware(CORSMiddleware,allow_origins=CORS_ORIGINS,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
def serialize(p):return {"id":p.id,"slug":p.slug,"practice_name":p.practice_name,"region_community":p.region_community,"language":p.language,"cultural_background":p.cultural_background,"traditional_claim":p.traditional_claim,"ingredients":p.ingredients,"intended_traditional_use":p.intended_traditional_use,"evidence_summary":p.evidence_summary,"evidence_limitations":p.evidence_limitations,"safety_concerns":p.safety_concerns,"evidence_classification":p.evidence_classification,"evidence_rationale":p.evidence_rationale,"review_status":p.review_status,"reviewer":p.reviewer,"demo_record":p.demo_record,"sources":[{"id":s.id,"title":s.title,"url":s.url,"doi":s.doi,"publication_year":s.publication_year,"verified":s.verified} for s in p.sources]}
@app.get('/api/health')
def health():return {"status":"ok","version":"0.3.0"}
@app.get('/api/practices')
def practices(q:str="",region:str="",language:str="",review_status:str="",db:Session=Depends(get_db)):
 query=db.query(models.Practice)
 if q:
  like=f"%{q}%";query=query.filter(or_(models.Practice.practice_name.ilike(like),models.Practice.ingredients.ilike(like),models.Practice.region_community.ilike(like),models.Practice.cultural_background.ilike(like)))
 if region:query=query.filter(models.Practice.region_community.ilike(f"%{region}%"))
 if language:query=query.filter(models.Practice.language.ilike(f"%{language}%"))
 if review_status:query=query.filter(models.Practice.review_status==review_status)
 rows=query.order_by(models.Practice.practice_name).all();return {"count":len(rows),"items":[serialize(p) for p in rows]}
@app.get('/api/practices/{pid}')
def practice(pid:int,db:Session=Depends(get_db)):
 p=db.get(models.Practice,pid)
 if not p:raise HTTPException(404,"Practice not found")
 return serialize(p)
@app.post('/api/admin/import/practices',dependencies=[Depends(require_admin)])
async def import_csv(file:UploadFile=File(...),db:Session=Depends(get_db)):
 if not file.filename.lower().endswith('.csv'):raise HTTPException(400,'CSV required')
 reader=csv.DictReader(io.StringIO((await file.read()).decode('utf-8-sig')));required={'practice_name','traditional_claim'}
 if not reader.fieldnames or not required.issubset(reader.fieldnames):raise HTTPException(400,f'Missing columns {required}')
 created=updated=0;errors=[]
 for n,row in enumerate(reader,start=2):
  name=(row.get('practice_name') or '').strip()
  if not name:errors.append({'row':n,'error':'practice name blank'});continue
  slug=slugify(name);p=db.query(models.Practice).filter_by(slug=slug).first();new=p is None
  if new:p=models.Practice(slug=slug,practice_name=name);db.add(p)
  for f in ['region_community','language','cultural_background','traditional_claim','ingredients','intended_traditional_use','evidence_summary','evidence_limitations','safety_concerns','evidence_classification','evidence_rationale','review_status','reviewer','story_consent']:
   if f in row:setattr(p,f,(row[f] or '').strip())
  p.review_status=p.review_status or 'unreviewed';db.flush();created+=int(new);updated+=int(not new)
  title=(row.get('source_title') or '').strip()
  if title:db.add(models.Source(practice_id=p.id,title=title,url=(row.get('source_url') or '').strip(),doi=(row.get('source_doi') or '').strip(),publication_year=int(row['source_year']) if (row.get('source_year') or '').isdigit() else None,verified=False))
 db.commit();return {'created':created,'updated':updated,'errors':errors,'source_records_unverified':True}
@app.post('/api/admin/ingest/text',dependencies=[Depends(require_admin)])
def ingest_text(data:schemas.IngestIn,db:Session=Depends(get_db)):
 if not db.get(models.Practice,data.practice_id):raise HTTPException(404,'Practice not found')
 if data.source_id and not db.get(models.Source,data.source_id):raise HTTPException(404,'Source not found')
 return {'chunks_created':ingest(db,data.practice_id,data.text,data.source_id)}
@app.post('/api/ask')
def ask(data:schemas.AskIn,db:Session=Depends(get_db)):
 t=time.perf_counter();out=answer(db,data.question);out['latency_ms']=round((time.perf_counter()-t)*1000,2);return out
@app.post('/api/stories')
def submit_story(data:schemas.StoryIn,db:Session=Depends(get_db)):
 s=models.Story(**data.model_dump(),moderation_status='pending');db.add(s);db.commit();db.refresh(s);return {'id':s.id,'moderation_status':'pending','message':'Not public unless consented and approved.'}
@app.get('/api/admin/stories',dependencies=[Depends(require_admin)])
def list_stories(db:Session=Depends(get_db)):return [{'id':s.id,'title':s.title,'story_text':s.story_text,'consent_to_publish':s.consent_to_publish,'consent_to_research_use':s.consent_to_research_use,'moderation_status':s.moderation_status} for s in db.query(models.Story).all()]
@app.post('/api/admin/approve-story/{sid}',dependencies=[Depends(require_admin)])
def approve_story(sid:int,data:schemas.ApprovalIn,db:Session=Depends(get_db)):
 s=db.get(models.Story,sid)
 if not s:raise HTTPException(404,'Story not found')
 if data.approved and not s.consent_to_publish:raise HTTPException(400,'Cannot publish without explicit consent')
 s.moderation_status='approved' if data.approved else 'rejected';db.commit();return {'status':s.moderation_status}
@app.post('/api/impact/survey')
def add_survey(data:schemas.SurveyIn,db:Session=Depends(get_db)):
 x=models.SurveyMetric(**data.model_dump());db.add(x);db.commit();db.refresh(x);return {'id':x.id}
@app.get('/api/impact')
def impact(db:Session=Depends(get_db)):return {'practice_count':db.query(models.Practice).count(),'reviewed_practices':db.query(models.Practice).filter_by(review_status='reviewed').count(),'approved_public_stories':db.query(models.Story).filter_by(moderation_status='approved',consent_to_publish=True).count(),'survey_metrics':db.query(models.SurveyMetric).count(),'regions':db.query(models.Practice.region_community).distinct().count(),'languages':db.query(models.Practice.language).distinct().count()}
@app.post('/api/admin/evaluation/cases',dependencies=[Depends(require_admin)])
def add_case(data:schemas.EvalIn,db:Session=Depends(get_db)):
 c=models.EvalCase(**data.model_dump());db.add(c);db.commit();db.refresh(c);return {'id':c.id}
@app.post('/api/admin/evaluation/run',dependencies=[Depends(require_admin)])
def run_eval(db:Session=Depends(get_db)):
 from .rag import retrieve
 cases=db.query(models.EvalCase).all()
 if not cases:raise HTTPException(400,'Add reviewed benchmark cases first')
 results=[]
 for c in cases:
  hits=retrieve(db,c.question,5);ids={h['source_id'] for h in hits if h['source_id']};expected={int(x) for x in c.expected_source_ids.split(',') if x.strip().isdigit()}
  p=len(ids&expected)/max(len(ids),1) if expected else 0;r=len(ids&expected)/max(len(expected),1) if expected else 0
  results.append({'case_id':c.id,'question':c.question,'precision_at_5':p,'recall_at_5':r,'retrieved_source_ids':list(ids),'should_abstain':c.should_abstain,'retrieval_empty':not hits})
 return {'count':len(results),'results':results,'warning':'Retrieval metrics are preliminary. Human review required for citation support, unsupported claims, safety and abstention.'}
@app.get('/api/admin/evaluation/cases',dependencies=[Depends(require_admin)])
def get_cases(db:Session=Depends(get_db)):return [{'id':c.id,'question':c.question,'expected_source_ids':c.expected_source_ids,'expected_keywords':c.expected_keywords,'should_abstain':c.should_abstain} for c in db.query(models.EvalCase).all()]
