from __future__ import annotations

from app.agents.base import AgentContext, AgentResult


class ReplyDrafterAgent:
    name = "reply_drafter"

    def run(
        self,
        context: AgentContext,
        priority: str,
        ticket_type: str,
        assigned_team: str,
        kb_solution: str | None,
        missing_details: list[str],
    ) -> AgentResult:
        intro = f"您好，{context.customer_name}，我们已经收到您的工单，并由 {assigned_team} 接手处理。"
        severity = {
            "P1": "该问题被识别为高优先级，我们会立即加急排查。",
            "P2": "该问题影响较大，我们会优先处理。",
            "P3": "我们已进入标准处理流程。",
            "P4": "我们已记录您的问题，并将按队列处理。",
        }.get(priority, "我们已进入标准处理流程。")
        category_line = f"当前系统初步判断该工单类型为：{ticket_type}。"
        kb_line = f"根据历史案例，建议您先核查：{kb_solution}" if kb_solution else "我们正在结合历史案例进行比对。"
        missing_line = "\n".join([f"- {item}" for item in missing_details])
        if missing_details:
            ask = f"为加快定位，请补充以下信息：\n{missing_line}"
        else:
            ask = "当前信息已较完整，工程师会继续排查并及时同步进展。"
        reply = "\n\n".join([intro, severity, category_line, kb_line, ask])
        return AgentResult(agent=self.name, output={"draft_reply": reply})
