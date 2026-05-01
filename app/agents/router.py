from __future__ import annotations

from app.agents.base import AgentResult

DEFAULT_TEAM_BY_TYPE = {
    "billing": "Finance Support",
    "access": "Identity & Access",
    "integration": "Platform Integrations",
    "bug": "Application Engineering",
    "performance": "Site Reliability",
    "data": "Data Platform",
    "feature_request": "Product Operations",
    "general": "Customer Success",
}


class RouterAgent:
    name = "router"

    def run(self, ticket_type: str, priority: str, kb_linked_team: str | None) -> AgentResult:
        assigned_team = kb_linked_team or DEFAULT_TEAM_BY_TYPE.get(ticket_type, "Customer Success")
        escalation = priority == "P1"
        queue = "expedite" if priority in {"P1", "P2"} else "standard"
        return AgentResult(
            agent=self.name,
            output={"assigned_team": assigned_team, "queue": queue, "escalation_required": escalation},
        )
