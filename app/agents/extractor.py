from __future__ import annotations

import re

from app.agents.base import AgentContext, AgentResult
from app.utils.text import top_tokens

ORDER_RE = re.compile(r"\b(?:ord|order|case|ticket)[-_ ]?(\d{4,})\b", re.IGNORECASE)
ERROR_RE = re.compile(r"\b([45]\d{2}|ERR[_-]?[A-Z0-9]+|NullPointer|TimeoutError)\b", re.IGNORECASE)
URL_RE = re.compile(r"https?://[^\s]+", re.IGNORECASE)
MODULE_RE = re.compile(r"\b(module|service|page|job|api)[: ]+([A-Za-z0-9_\-/]+)", re.IGNORECASE)


class ExtractorAgent:
    name = "extractor"

    def run(self, context: AgentContext) -> AgentResult:
        text = context.full_text
        orders = ORDER_RE.findall(text)
        errors = ERROR_RE.findall(text)
        urls = URL_RE.findall(text)
        modules = [match[1] for match in MODULE_RE.findall(text)]
        entities = {
            "order_refs": orders,
            "error_codes": errors,
            "urls": urls,
            "modules": modules,
            "top_tokens": top_tokens(text),
            "environment": context.environment,
            "channel": context.channel,
        }
        return AgentResult(agent=self.name, output=entities)
