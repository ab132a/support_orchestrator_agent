import sqlite3
from collections import Counter

from app.repositories.ticket_repo import TicketRepository


class AnalyticsService:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.repo = TicketRepository(db)

    def summary(self) -> dict:
        tickets, total = self.repo.list(limit=1000)
        by_priority = Counter(item.priority for item in tickets)
        by_team = Counter(item.assigned_team for item in tickets)
        by_type = Counter(item.ticket_type for item in tickets)
        open_tickets = sum(1 for item in tickets if item.status in {"open", "in_progress", "waiting_customer"})
        resolved_tickets = sum(1 for item in tickets if item.status in {"resolved", "closed"})
        avg_kb_confidence = round(sum(item.kb_confidence for item in tickets) / total, 4) if total else 0.0
        return {
            "total_tickets": total,
            "open_tickets": open_tickets,
            "resolved_tickets": resolved_tickets,
            "avg_kb_confidence": avg_kb_confidence,
            "by_priority": dict(by_priority),
            "by_team": dict(by_team),
            "by_type": dict(by_type),
        }
