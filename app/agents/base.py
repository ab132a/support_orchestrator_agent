from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentContext:
    title: str
    description: str
    customer_name: str
    customer_email: str
    company: str | None
    channel: str
    environment: str
    product_area: str | None
    raw_payload: dict[str, Any] = field(default_factory=dict)

    @property
    def full_text(self) -> str:
        return f"{self.title}\n{self.description}"


@dataclass
class AgentResult:
    agent: str
    output: dict[str, Any]
