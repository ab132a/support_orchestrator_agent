from dataclasses import dataclass
from typing import Any


@dataclass
class Ticket:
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
    raw_payload: dict[str, Any]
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
    sla_deadline: str | None
    sentiment_score: float
    status: str
    created_at: str
    updated_at: str
