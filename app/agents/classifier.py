from __future__ import annotations

from app.agents.base import AgentContext, AgentResult
from app.models.enums import TicketType
from app.utils.text import keyword_score


TYPE_RULES = {
    TicketType.BILLING.value: ["billing", "invoice", "refund", "charge", "payment", "deduction", "发票", "退款", "扣费"],
    TicketType.ACCESS.value: ["login", "password", "permission", "auth", "sso", "access", "验证码", "登录", "权限"],
    TicketType.INTEGRATION.value: ["api", "sdk", "webhook", "callback", "token", "signature", "401", "403", "集成"],
    TicketType.BUG.value: ["bug", "error", "exception", "500", "502", "crash", "白屏", "报错", "异常"],
    TicketType.PERFORMANCE.value: ["slow", "latency", "timeout", "卡", "慢", "性能", "超时"],
    TicketType.DATA.value: ["data", "sync", "missing", "duplicate", "导出", "统计", "数据"],
    TicketType.FEATURE_REQUEST.value: ["feature", "enhancement", "request", "需求", "优化", "支持", "希望"],
}


class ClassifierAgent:
    name = "classifier"

    def run(self, context: AgentContext) -> AgentResult:
        text = context.full_text.lower()
        best_type = TicketType.GENERAL.value
        best_score = 0.0
        for ticket_type, keywords in TYPE_RULES.items():
            score = keyword_score(text, keywords)
            if score > best_score:
                best_type = ticket_type
                best_score = score
        return AgentResult(agent=self.name, output={"ticket_type": best_type, "confidence": best_score})
