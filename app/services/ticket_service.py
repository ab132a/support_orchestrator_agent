from __future__ import annotations

import sqlite3

from app.agents.base import AgentContext
from app.agents.orchestrator import TicketOrchestrator
from app.repositories.audit_repo import AuditRepository
from app.repositories.kb_repo import KBRepository
from app.repositories.ticket_repo import TicketRepository
from app.schemas.ticket import TicketCreate


class TicketService:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db
        self.ticket_repo = TicketRepository(db)
        self.kb_repo = KBRepository(db)
        self.audit_repo = AuditRepository(db)
        self.orchestrator = TicketOrchestrator()

    def _build_context(self, payload: TicketCreate) -> AgentContext:
        return AgentContext(
            title=payload.title,
            description=payload.description,
            customer_name=payload.customer_name,
            customer_email=payload.customer_email,
            company=payload.company,
            channel=payload.channel,
            environment=payload.environment,
            product_area=payload.product_area,
            raw_payload=payload.raw_payload,
        )

    def intake(self, payload: TicketCreate):
        context = self._build_context(payload)
        result = self.orchestrator.run(
            context=context,
            kb_articles=self.kb_repo.list(),
            recent_tickets=self.ticket_repo.recent(limit=50),
        )
        ticket = self.ticket_repo.create(
            external_ref=payload.external_ref,
            title=payload.title,
            description=payload.description,
            customer_name=payload.customer_name,
            customer_email=payload.customer_email,
            company=payload.company,
            channel=payload.channel,
            environment=payload.environment,
            product_area=payload.product_area,
            raw_payload=payload.raw_payload,
            ticket_type=result.ticket_type,
            priority=result.priority,
            assigned_team=result.assigned_team,
            matched_kb_title=result.matched_kb_title,
            kb_confidence=result.kb_confidence,
            duplicate_of_ticket_id=result.duplicate_of_ticket_id,
            extracted_entities=result.extracted_entities,
            triage_summary=result.triage_summary,
            draft_reply=result.draft_reply,
            suggested_actions=result.suggested_actions,
            sla_deadline=result.sla_deadline,
            sentiment_score=result.sentiment_score,
            status="open",
        )
        self.audit_repo.log(ticket.id, "system", "ticket_created", {"title": ticket.title, "channel": ticket.channel})
        for step in result.agent_trace:
            self.audit_repo.log(ticket.id, step["agent"], "agent_output", step["output"])
        self.db.commit()
        return ticket

    def list_tickets(self, status: str | None = None, team: str | None = None, limit: int = 100, offset: int = 0):
        return self.ticket_repo.list(status=status, team=team, limit=limit, offset=offset)

    def get_ticket(self, ticket_id: int):
        return self.ticket_repo.get(ticket_id)

    def update_status(self, ticket_id: int, status: str):
        ticket = self.ticket_repo.update(ticket_id, status=status)
        if not ticket:
            raise ValueError("ticket not found")
        self.audit_repo.log(ticket.id, "operator", "status_updated", {"status": status})
        self.db.commit()
        return ticket

    def add_comment(self, ticket_id: int, author: str, comment: str):
        ticket = self.ticket_repo.get(ticket_id)
        if not ticket:
            raise ValueError("ticket not found")
        self.audit_repo.add_comment(ticket_id=ticket_id, author=author, comment=comment)
        self.audit_repo.log(ticket.id, author, "comment_added", {"comment": comment})
        self.db.commit()
        return self.ticket_repo.get(ticket_id)

    def rerun_triage(self, ticket_id: int):
        ticket = self.ticket_repo.get(ticket_id)
        if not ticket:
            raise ValueError("ticket not found")
        payload = TicketCreate(
            title=ticket.title,
            description=ticket.description,
            customer_name=ticket.customer_name,
            customer_email=ticket.customer_email,
            company=ticket.company,
            channel=ticket.channel,
            environment=ticket.environment,
            product_area=ticket.product_area,
            external_ref=ticket.external_ref,
            raw_payload=ticket.raw_payload,
        )
        context = self._build_context(payload)
        result = self.orchestrator.run(context, self.kb_repo.list(), self.ticket_repo.recent(limit=50))
        updated = self.ticket_repo.update(
            ticket_id,
            ticket_type=result.ticket_type,
            priority=result.priority,
            assigned_team=result.assigned_team,
            matched_kb_title=result.matched_kb_title,
            kb_confidence=result.kb_confidence,
            duplicate_of_ticket_id=result.duplicate_of_ticket_id,
            extracted_entities=result.extracted_entities,
            triage_summary=result.triage_summary,
            draft_reply=result.draft_reply,
            suggested_actions=result.suggested_actions,
            sla_deadline=result.sla_deadline,
            sentiment_score=result.sentiment_score,
        )
        self.audit_repo.log(updated.id, "system", "triage_rerun", {"priority": updated.priority, "assigned_team": updated.assigned_team})
        self.db.commit()
        return updated
