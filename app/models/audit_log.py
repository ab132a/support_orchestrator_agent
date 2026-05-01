from dataclasses import dataclass
from typing import Any


@dataclass
class AuditLog:
    id: int
    ticket_id: int | None
    actor: str
    event_type: str
    payload: dict[str, Any]
    created_at: str
