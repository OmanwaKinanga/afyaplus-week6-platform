"""AfyaPlus Platform API (Week 6 capstone).

Routes
  GET  /health        open, for probes
  POST /token         log in, get a JWT
  POST /triage        nurse, doctor, admin   (receptionist gets 403)
  POST /agent         any logged-in staff     (clinic questions answered with MCP tools)
  GET  /admin/stats   admin only

Run: uvicorn api.main:app --reload
"""
import time
import uuid

from fastapi import Depends, FastAPI, Request

from api.auth import current_user, login, require_roles
from api.logs import log_event
from api.models import (AgentRequest, AgentResponse, HealthResponse, StatsResponse,
                        TokenRequest, TokenResponse, TriageRequest, TriageResponse)
from api.triage import run_triage
from api.version import SERVICE_NAME, VERSION

app = FastAPI(title="AfyaPlus Platform API", version=VERSION)
counters = {"triage": 0, "agent": 0}


@app.middleware("http")
async def request_logger(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
    request.state.request_id = request_id
    start = time.time()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    log_event(request_id=request_id, event="request", method=request.method, path=request.url.path,
              status=response.status_code, ms=round((time.time() - start) * 1000))
    return response


@app.get("/health", response_model=HealthResponse)
def health():
    return {"service": SERVICE_NAME, "version": VERSION, "status": "ok"}


@app.post("/token", response_model=TokenResponse)
def token(body: TokenRequest):
    return login(body.username, body.password)


@app.post("/triage", response_model=TriageResponse)
def triage(body: TriageRequest, request: Request, user: dict = Depends(require_roles("nurse", "doctor", "admin"))):
    counters["triage"] += 1
    result = run_triage(body.message, body.patient_age, body.language)
    log_event(request_id=request.state.request_id, event="triage", user=user["username"],
              priority=result["priority"], model=result["model"])
    return {**result, "request_id": request.state.request_id}


@app.post("/agent", response_model=AgentResponse)
def agent(body: AgentRequest, request: Request, user: dict = Depends(current_user)):
    from agent.clinic_agent import ask_agent
    counters["agent"] += 1
    rid = request.state.request_id
    log_event(request_id=rid, event="agent_start", user=user["username"], question=body.question)
    result = ask_agent(body.question, request_id=rid)
    log_event(request_id=rid, event="agent_end", tools_used=result["tools_used"], model=result["model"])
    return {**result, "request_id": rid}


@app.get("/admin/stats", response_model=StatsResponse)
def stats(user: dict = Depends(require_roles("admin"))):
    return {"triage_calls": counters["triage"], "agent_calls": counters["agent"], "version": VERSION}
