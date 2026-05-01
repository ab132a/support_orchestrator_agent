from pydantic import BaseModel


class AnalyticsSummary(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    avg_kb_confidence: float
    by_priority: dict[str, int]
    by_team: dict[str, int]
    by_type: dict[str, int]
