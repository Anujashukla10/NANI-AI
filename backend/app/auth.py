from fastapi import Header,HTTPException
from .config import ADMIN_KEY
def require_admin(x_admin_key:str|None=Header(default=None)):
 if not ADMIN_KEY:raise HTTPException(503,"Set NANI_ADMIN_KEY in backend .env")
 if x_admin_key!=ADMIN_KEY:raise HTTPException(401,"Admin key missing or invalid")
 return True
