from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime

from app.models.ticket import Ticket


class TicketRepository:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db

    def _row_to_ticket(self, row: sqlite3.Row | None) -> Ticket | None:
        if row is None:
            return None
        data = dict(row)
        data["raw_payload"] = json.loads(data["raw_payload"])
        data["extracted_entities"] = json.loads(data["extracted_entities"])
        data["suggested_actions"] = json.loads(data["suggested_actions"])
        return Ticket(**data)

    def _serialize(self, data: dict) -> dict:
        data = data.copy()
        data["raw_payload"] = json.dumps(data["raw_payload"], ensure_ascii=False)
        data["extracted_entities"] = json.dumps(data["extracted_entities"], ensure_ascii=False)
        data["suggested_actions"] = json.dumps(data["suggested_actions"], ensure_ascii=False)
        if data.get("sla_deadline") is not None:
            data["sla_deadline"] = data["sla_deadline"].isoformat()
        now = datetime.now(UTC).isoformat()
        data.setdefault("created_at", now)
        data["updated_at"] = now
        return data

    def create(self, **data) -> Ticket:
        payload = self._serialize(data)
        cur = self.db.execute(
            """
            INSERT INTO tickets(
                external_ref, title, description, customer_name, customer_email, company, channel, environment,
                product_area, raw_payload, ticket_type, priority, assigned_team, matched_kb_title, kb_confidence,
                duplicate_of_ticket_id, extracted_entities, triage_summary, draft_reply, suggested_actions,
                sla_deadline, sentiment_score, status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.get("external_ref"), payload["title"], payload["description"], payload["customer_name"],
                payload["customer_email"], payload.get("company"), payload["channel"], payload["environment"],
                payload.get("product_area"), payload["raw_payload"], payload["ticket_type"], payload["priority"],
                payload["assigned_team"], payload.get("matched_kb_title"), payload["kb_confidence"],
                payload.get("duplicate_of_ticket_id"), payload["extracted_entities"], payload["triage_summary"],
                payload["draft_reply"], payload["suggested_actions"], payload.get("sla_deadline"), payload["sentiment_score"],
                payload["status"], payload["created_at"], payload["updated_at"]
            )
        )
        row = self.db.execute("SELECT * FROM tickets WHERE id = ?", (cur.lastrowid,)).fetchone()
        return self._row_to_ticket(row)

    def get(self, ticket_id: int) -> Ticket | None:
        row = self.db.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        return self._row_to_ticket(row)

    def list(self, status: str | None = None, team: str | None = None, limit: int = 100, offset: int = 0) -> tuple[list[Ticket], int]:
        clauses = []
        params: list = []
        if status:
            clauses.append("status = ?")
            params.append(status)
        if team:
            clauses.append("assigned_team = ?")
            params.append(team)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self.db.execute(
            f"SELECT * FROM tickets {where} ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (*params, limit, offset),
        ).fetchall()
        total = self.db.execute(f"SELECT COUNT(*) AS c FROM tickets {where}", tuple(params)).fetchone()["c"]
        return [self._row_to_ticket(row) for row in rows], total

    def recent(self, limit: int = 50) -> list[Ticket]:
        rows = self.db.execute("SELECT * FROM tickets ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._row_to_ticket(row) for row in rows]

    def update(self, ticket_id: int, **changes) -> Ticket | None:
        current = self.get(ticket_id)
        if not current:
            return None
        data = current.__dict__.copy()
        data.update(changes)
        payload = self._serialize(data)
        self.db.execute(
            """
            UPDATE tickets SET
                external_ref=?, title=?, description=?, customer_name=?, customer_email=?, company=?, channel=?, environment=?,
                product_area=?, raw_payload=?, ticket_type=?, priority=?, assigned_team=?, matched_kb_title=?, kb_confidence=?,
                duplicate_of_ticket_id=?, extracted_entities=?, triage_summary=?, draft_reply=?, suggested_actions=?,
                sla_deadline=?, sentiment_score=?, status=?, updated_at=?
            WHERE id=?
            """,
            (
                payload.get("external_ref"), payload["title"], payload["description"], payload["customer_name"],
                payload["customer_email"], payload.get("company"), payload["channel"], payload["environment"],
                payload.get("product_area"), payload["raw_payload"], payload["ticket_type"], payload["priority"],
                payload["assigned_team"], payload.get("matched_kb_title"), payload["kb_confidence"],
                payload.get("duplicate_of_ticket_id"), payload["extracted_entities"], payload["triage_summary"],
                payload["draft_reply"], payload["suggested_actions"], payload.get("sla_deadline"), payload["sentiment_score"],
                payload["status"], payload["updated_at"], ticket_id,
            ),
        )
        return self.get(ticket_id)
