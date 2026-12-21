"""Pydantic request and response models for the AfyaPlus platform API."""
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class TokenRequest(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=6, max_length=64)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    expires_in_minutes: int


class HealthResponse(BaseModel):
    service: str
    version: str
    status: str


class TriageRequest(BaseModel):
    message: str = Field(min_length=5, max_length=1000, description="What the patient or caller said")
    patient_age: Optional[int] = Field(default=None, ge=0, le=120)
    language: Literal["en", "sw"] = "en"


class TriageResponse(BaseModel):
    priority: Literal["EMERGENCY", "URGENT", "ROUTINE"]
    reason: str
    next_step: str
    disclaimer: str
    model: str
    request_id: str


class AgentRequest(BaseModel):
    question: str = Field(min_length=5, max_length=500)


class AgentResponse(BaseModel):
    answer: str
    tools_used: List[str]
    model: str
    request_id: str


class StatsResponse(BaseModel):
    triage_calls: int
    agent_calls: int
    version: str
