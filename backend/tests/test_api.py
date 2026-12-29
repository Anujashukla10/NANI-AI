import os
os.environ['DATABASE_URL']='sqlite:///./test_nani.db';os.environ['NANI_ADMIN_KEY']='test-key'
from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_health():assert client.get('/api/health').json()['status']=='ok'
def test_list():assert 'items' in client.get('/api/practices').json()
def test_ask_has_disclaimer():assert 'disclaimer' in client.post('/api/ask',json={'question':'unrelated xyzqv'}).json()
def test_admin_protected():assert client.post('/api/admin/ingest/text',json={'practice_id':1,'title':'x','text':'This is sufficiently long test text for source ingestion.'}).status_code==401
