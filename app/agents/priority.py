from __future__ import annotations

from app.agents.base import AgentContext, AgentResult
from app.models.enums import PriorityLevel

SEVERE_HINTS = ["production", "outage", "all users", "critical", "p0", "无法使用", "全量", "大面积", "宕机"]
HIGH_HINTS = ["urgent", "vip", "blocked", "blocked release", "401", "403", "500", "slow", "timeout", "高优先级"]
NEGATIVE_HINTS = ["angry", "complaint", "frustrated", "terrible", "无法", "很慢", "失败", "紧急"]


class PriorityAgent:
    name = "priority"

    def run(self, context: AgentContext) -> AgentResult:
        text = context.full_text.lower()
        score = 0
        if context.environment.lower() == "production":
            score += 2
        if context.channel.lower() in {"vip", "phone", "slack"}:
            score += 1
        if any(hint in text for hint in SEVERE_HINTS):
            score += 4
        if any(hint in text for hint in HIGH_HINTS):
            score += 2
        sentiment = -0.1 * sum(1 for hint in NEGATIVE_HINTS if hint in text)
        score += int(abs(sentiment) * 10)

        if score >= 5:
            priority = PriorityLevel.P1.value
        elif score >= 3:
            priority = PriorityLevel.P2.value
        elif score >= 1:
            priority = PriorityLevel.P3.value
        else:
            priority = PriorityLevel.P4.value
        return AgentResult(agent=self.name, output={"priority": priority, "sentiment_score": round(sentiment, 3), "risk_score": score})
