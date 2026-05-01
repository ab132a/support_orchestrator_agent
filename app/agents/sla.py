from __future__ import annotations

from app.agents.base import AgentResult
from app.utils.time import compute_sla_deadline


class SLAAgent:
    name = "sla"

    def run(self, priority: str) -> AgentResult:
        deadline = compute_sla_deadline(priority)
        return AgentResult(agent=self.name, output={"sla_deadline": deadline})
