"""AfyaPlus platform API.

Endpoints:
  POST /token   - issue a JWT for a demo user
  GET  /health  - liveness check
  POST /triage  - authenticated; runs the LangChain triage agent

Run: uvicorn main:app --reload
"""
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from pydantic import BaseModel

load_dotenv()

SECRET = os.getenv("JWT_SECRET", "dev-secret-change-me")
ALGO = "HS256"
TOKEN_TTL = timedelta(hours=2)

app = FastAPI(title="AfyaPlus Platform API")
bearer = HTTPBearer(auto_error=False)


class TokenRequest(BaseModel):
    username: str
    password: str


class TriageRequest(BaseModel):
    message: str
    session_id: str = "default"


# demo users - replace with a real user store in production
USERS = {
    "nurse": "afya2024",
    "doctor": "afya2024",
    "admin": "afya2024",
}


def create_token(username: str) -> str:
    payload = {
        "sub": username,
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + TOKEN_TTL,
    }
    return jwt.encode(payload, SECRET, algorithm=ALGO)


def verify_token(creds: HTTPAuthorizationCredentials = Depends(bearer)) -> str:
    if creds is None:
        raise HTTPException(status_code=401, detail="missing bearer token")
    try:
        payload = jwt.decode(creds.credentials, SECRET, algorithms=[ALGO])
        return payload["sub"]
    except JWTError:
        raise HTTPException(status_code=401, detail="invalid or expired token")


@app.post("/token")
def token(req: TokenRequest):
    if USERS.get(req.username) != req.password:
        raise HTTPException(status_code=401, detail="bad credentials")
    return {"access_token": create_token(req.username), "token_type": "bearer"}


@app.get("/health")
def health():
    return {"status": "ok", "service": "afyaplus-platform"}


@app.post("/triage")
def triage(req: TriageRequest, user: str = Depends(verify_token)):
    """Run the LangChain triage agent on a patient message."""
    from agent.triage_agent import run_triage
    result = run_triage(req.message, req.session_id)
    return {"user": user, "session_id": req.session_id, "result": result}
