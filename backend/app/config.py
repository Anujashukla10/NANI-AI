import os
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./nani_ai.db")
ADMIN_KEY=os.getenv("NANI_ADMIN_KEY","")
OPENAI_API_KEY=os.getenv("OPENAI_API_KEY","")
OPENAI_MODEL=os.getenv("OPENAI_MODEL","gpt-4o-mini")
USE_EMBEDDINGS=os.getenv("USE_EMBEDDINGS","false").lower()=="true"
EMBEDDING_MODEL=os.getenv("EMBEDDING_MODEL","sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
RAG_MIN_SCORE=float(os.getenv("RAG_MIN_SCORE","0.10"))
CORS_ORIGINS=os.getenv("CORS_ORIGINS","http://localhost:5173").split(",")
