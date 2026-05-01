from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from app.agents.base import AgentContext
from app.agents.classifier import ClassifierAgent
from app.agents.extractor import ExtractorAgent
from app.agents.kb_matcher import KBMatcherAgent
from app.agents.priority import PriorityAgent
from app.agents.reply_drafter import ReplyDrafterAgent
from app.agents.router import RouterAgent
from app.agents.sla import SLAAgent
from app.models.kb_article import KBArticle
from app.models.ticket import Ticket
from app.utils.text import jaccard_similarity


@dataclass
class OrchestrationResult:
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
    sla_deadline: Any
    sentiment_score: float
    agent_trace: list[dict[str, Any]]


class TicketOrchestrator:
    def __init__(self) -> None:
        self.classifier = ClassifierAgent()
        self.extractor = ExtractorAgent()
        self.priority = PriorityAgent()
        self.kb_matcher = KBMatcherAgent()
        self.router = RouterAgent()
        self.reply_drafter = ReplyDrafterAgent()
        self.sla = SLAAgent()

    def _find_duplicate(self, context: AgentContext, recent_tickets: list[Ticket]) -> tuple[int | None, float]:
        best_id = None
        best_score = 0.0
        text = context.full_text
        for ticket in recent_tickets:
            score = jaccard_similarity(text, f"{ticket.title}\n{ticket.description}")
            if score > best_score:
                best_id = ticket.id
                best_score = score
        if best_score >= 0.65:
            return best_id, round(best_score, 4)
        return None, round(best_score, 4)

    def _missing_details(self, context: AgentContext, extracted_entities: dict[str, Any], ticket_type: str) -> list[str]:
        missing: list[str] = []
        if ticket_type in {"bug", "integration", "performance"} and not extracted_entities.get("error_codes"):
            missing.append("报错码、截图或日志片段")
        if context.environment == "unknown":
            missing.append("问题发生环境（production / staging / test）")
        if ticket_type == "billing" and not extracted_entities.get("order_refs"):
            missing.append("订单号或账单编号")
        if ticket_type in {"bug", "performance"} and not extracted_entities.get("urls"):
            missing.append("发生问题的页面链接或接口路径")
        return missing

    def run(self, context: AgentContext, kb_articles: list[KBArticle], recent_tickets: list[Ticket]) -> OrchestrationResult:
        trace: list[dict[str, Any]] = []

        classifier_result = self.classifier.run(context)
        ticket_type = classifier_result.output["ticket_type"]
        trace.append(asdict(classifier_result))

        extractor_result = self.extractor.run(context)
        extracted_entities = extractor_result.output
        trace.append(asdict(extractor_result))

        priority_result = self.priority.run(context)
        priority = priority_result.output["priority"]
        sentiment_score = priority_result.output["sentiment_score"]
        trace.append(asdict(priority_result))

        kb_result = self.kb_matcher.run(context, kb_articles, ticket_type)
        trace.append(asdict(kb_result))

        duplicate_of_ticket_id, duplicate_score = self._find_duplicate(context, recent_tickets)
        duplicate_payload = {
            "duplicate_of_ticket_id": duplicate_of_ticket_id,
            "duplicate_score": duplicate_score,
        }
        trace.append({"agent": "duplicate_detector", "output": duplicate_payload})

        router_result = self.router.run(ticket_type, priority, kb_result.output.get("linked_team"))
        assigned_team = router_result.output["assigned_team"]
        trace.append(asdict(router_result))

        sla_result = self.sla.run(priority)
        trace.append(asdict(sla_result))

        missing_details = self._missing_details(context, extracted_entities, ticket_type)
        reply_result = self.reply_drafter.run(
            context=context,
            priority=priority,
            ticket_type=ticket_type,
            assigned_team=assigned_team,
            kb_solution=kb_result.output.get("solution"),
            missing_details=missing_details,
        )
        trace.append(asdict(reply_result))

        suggested_actions = [
            f"Assign to {assigned_team}",
            f"Set priority to {priority}",
        ]
        if kb_result.output.get("title"):
            suggested_actions.append(f"Link knowledge article: {kb_result.output['title']}")
        if duplicate_of_ticket_id:
            suggested_actions.append(f"Merge or relate with ticket #{duplicate_of_ticket_id}")
        if router_result.output.get("escalation_required"):
            suggested_actions.append("Trigger incident escalation workflow")
        suggested_actions.extend([f"Request: {item}" for item in missing_details])

        triage_summary = (
            f"Ticket classified as {ticket_type}; priority {priority}; assigned to {assigned_team}. "
            f"KB confidence={kb_result.output.get('confidence', 0.0)}; duplicate_score={duplicate_score}."
        )

        return OrchestrationResult(
            ticket_type=ticket_type,
            priority=priority,
            assigned_team=assigned_team,
            matched_kb_title=kb_result.output.get("title"),
            kb_confidence=float(kb_result.output.get("confidence") or 0.0),
            duplicate_of_ticket_id=duplicate_of_ticket_id,
            extracted_entities=extracted_entities,
            triage_summary=triage_summary,
            draft_reply=reply_result.output["draft_reply"],
            suggested_actions=suggested_actions,
            sla_deadline=sla_result.output["sla_deadline"],
            sentiment_score=sentiment_score,
            agent_trace=trace,
        )
