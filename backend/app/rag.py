import re,json
from sqlalchemy.orm import Session
from .models import Practice,Source,KnowledgeChunk
from .config import USE_EMBEDDINGS,EMBEDDING_MODEL,RAG_MIN_SCORE,OPENAI_API_KEY,OPENAI_MODEL
DISCLAIMER="NANI AI is an educational cultural archive, not medical advice, diagnosis, or treatment. Do not use it for personal health decisions."
def split_chunks(text,size=850,overlap=120):
 text=re.sub(r"\s+"," ",text).strip();out=[];start=0
 while start<len(text):
  out.append(text[start:start+size])
  if start+size>=len(text):break
  start+=size-overlap
 return out
def embed_texts(texts):
 if not USE_EMBEDDINGS:return []
 from sentence_transformers import SentenceTransformer
 return SentenceTransformer(EMBEDDING_MODEL).encode(texts,normalize_embeddings=True).tolist()
def ingest(db,practice_id,text,source_id=None):
 db.query(KnowledgeChunk).filter_by(practice_id=practice_id,source_id=source_id).delete();parts=split_chunks(text);vectors=embed_texts(parts) if USE_EMBEDDINGS else []
 for i,part in enumerate(parts):db.add(KnowledgeChunk(practice_id=practice_id,source_id=source_id,chunk_index=i,text=part,embedding_json=json.dumps(vectors[i]) if vectors else ""))
 db.commit();return len(parts)
def lexical_score(query,text):
 q=set(re.findall(r"[a-z0-9]+",query.lower()));t=set(re.findall(r"[a-z0-9]+",text.lower()));return len(q&t)/max(len(q),1)
def retrieve(db,question,k=5):
 chunks=db.query(KnowledgeChunk).all()
 if not chunks:
  for p in db.query(Practice).all():
   text=f"Practice {p.practice_name}; Region {p.region_community}; Cultural background {p.cultural_background}; Traditional claim {p.traditional_claim}; Ingredients {p.ingredients}; Traditional use {p.intended_traditional_use}; Evidence {p.evidence_summary}; Limitations {p.evidence_limitations}; Safety {p.safety_concerns}"
   chunks.append(type("Temp",(),{"id":0,"practice_id":p.id,"source_id":None,"text":text,"embedding_json":""})())
 qvec=embed_texts([question])[0] if USE_EMBEDDINGS else None;ranked=[]
 for c in chunks:
  score=lexical_score(question,c.text)
  if qvec is not None and c.embedding_json:
   import numpy as np
   score=.45*score+.55*max(0,float(np.dot(qvec,np.array(json.loads(c.embedding_json)))))
  ranked.append((score,c))
 ranked.sort(key=lambda x:x[0],reverse=True)
 return [{"score":round(s,4),"chunk_id":c.id,"practice_id":c.practice_id,"source_id":c.source_id,"text":c.text} for s,c in ranked[:k] if s>0]
def source_info(db,sid):
 if not sid:return None
 s=db.get(Source,sid)
 return {"source_id":s.id,"title":s.title,"url":s.url,"doi":s.doi,"year":s.publication_year,"verified":s.verified} if s else None
def answer(db,question):
 hits=retrieve(db,question);sources=[source_info(db,s) for s in {h['source_id'] for h in hits if h['source_id']}]
 if not hits or hits[0]['score']<RAG_MIN_SCORE:return {"answer":"No sufficiently relevant source-backed record was retrieved. Evidence is insufficient in this archive; I will not infer an answer.","retrieved":hits,"sources":sources,"abstained":True,"mode":"abstention","disclaimer":DISCLAIMER}
 context="\n".join(f"[Chunk {h['chunk_id']} | Source #{h['source_id']} | Practice #{h['practice_id']}] {h['text']}" for h in hits)
 text="Retrieved passages are ready for review. This is retrieval-only mode; inspect the passages and source records.";mode="retrieval-only"
 if OPENAI_API_KEY:
  try:
   from openai import OpenAI
   client=OpenAI(api_key=OPENAI_API_KEY)
   system="NANI AI is an educational cultural research assistant. Use ONLY retrieved context. Separate cultural tradition/claims from scientific findings. Never diagnose, prescribe, recommend treatment, or suggest medication changes. Never invent sources or citations. Cite exact [Source #N] markers. If evidence is insufficient say so. Explain uncertainty and limitations.\n\n"+context
   res=client.chat.completions.create(model=OPENAI_MODEL,temperature=.1,messages=[{"role":"system","content":system},{"role":"user","content":question}]);text=res.choices[0].message.content or text;mode="RAG+LLM"
  except Exception:text+=" LLM call failed; retrieved passages remain available."
 return {"answer":text,"retrieved":hits,"sources":sources,"abstained":False,"mode":mode,"disclaimer":DISCLAIMER}
