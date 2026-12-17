from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    website: HttpUrl | None = None
    description: str = Field(default="", max_length=4000)
    offerings: str = Field(default="", max_length=4000)
    ideal_customer: str = Field(default="", max_length=4000)
    value_proposition: str = Field(default="", max_length=4000)
    geography: str = Field(default="", max_length=200)


class Workspace(ORMModel, WorkspaceCreate):
    id: str
    created_at: datetime


class ProspectCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=200)
    contact_name: str | None = Field(default=None, max_length=200)
    role: str | None = Field(default=None, max_length=200)
    source_name: str = Field(min_length=2, max_length=120)
    source_url: HttpUrl
    evidence: str = Field(min_length=10, max_length=5000)
    observed_at: datetime
    fit_rationale: str = Field(min_length=5, max_length=2000)
    intent_score: int = Field(ge=0, le=100)
    outreach_draft: str = Field(min_length=10, max_length=5000)


class ProspectStatus(StrEnum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class Prospect(ORMModel, ProspectCreate):
    id: str
    status: ProspectStatus = ProspectStatus.pending
    created_at: datetime
    decision_at: datetime | None = None


class ProspectDecision(BaseModel):
    decision: ProspectStatus
    edited_draft: str | None = Field(default=None, min_length=10, max_length=5000)


class DecisionResult(BaseModel):
    prospect: Prospect
    message_delivery: str = "not_configured"
    note: str = "Approval records authorization only. No message has been sent."


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
