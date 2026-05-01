from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime

from app.models.audit_log import AuditLog
from app.models.comment import TicketComment


class AuditRepository:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db

    def log(self, ticket_id: int | None, actor: str, event_type: str, payload: dict) -> AuditLog:
        created_at = datetime.now(UTC).isoformat()
        cur = self.db.execute(
            "INSERT INTO audit_logs(ticket_id, actor, event_type, payload, created_at) VALUES (?, ?, ?, ?, ?)",
            (ticket_id, actor, event_type, json.dumps(payload, ensure_ascii=False, default=str), created_at),
        )
        return AuditLog(id=cur.lastrowid, ticket_id=ticket_id, actor=actor, event_type=event_type, payload=payload, created_at=created_at)

    def add_comment(self, ticket_id: int, author: str, comment: str) -> TicketComment:
        created_at = datetime.now(UTC).isoformat()
        cur = self.db.execute(
            "INSERT INTO ticket_comments(ticket_id, author, comment, created_at) VALUES (?, ?, ?, ?)",
            (ticket_id, author, comment, created_at),
        )
        return TicketComment(id=cur.lastrowid, ticket_id=ticket_id, author=author, comment=comment, created_at=created_at)

    def comments_for_ticket(self, ticket_id: int) -> list[TicketComment]:
        rows = self.db.execute("SELECT * FROM ticket_comments WHERE ticket_id = ? ORDER BY created_at ASC", (ticket_id,)).fetchall()
        return [TicketComment(**dict(row)) for row in rows]
