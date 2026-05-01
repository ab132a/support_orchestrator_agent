from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class TicketCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10)
    customer_name: str
    customer_email: str
    company: str | None = None
    channel: str = "portal"
    environment: str = "unknown"
    product_area: str | None = None
    external_ref: str | None = None
    raw_payload: dict[str, Any] = Field(default_factory=dict)


class TicketCommentCreate(BaseModel):
    author: str
    comment: str = Field(..., min_length=1)


class TicketStatusUpdate(BaseModel):
    status: str


class TicketRead(BaseModel):
    id: int
    external_ref: str | None
    title: str
    description: str
    customer_name: str
    customer_email: str
    company: str | None
    channel: str
    environment: str
    product_area: str | None
    ticket_type: str
    priority: str
    assigned_team: str
    matched_kb_title: str | None
    kb_confidence: float
    duplicate_of_ticket_id: int | None
    extracted_entities: dict[str, Any]
    triage_summary: str
    draft_reply: str
    suggested_actions: list[str]
    sla_deadline: datetime | None
    sentiment_score: float
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TicketListResponse(BaseModel):
    items: list[TicketRead]
    total: int
