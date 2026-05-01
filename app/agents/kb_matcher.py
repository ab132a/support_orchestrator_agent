from __future__ import annotations

from dataclasses import asdict, dataclass

from app.agents.base import AgentContext, AgentResult
from app.models.kb_article import KBArticle
from app.utils.text import jaccard_similarity, keyword_score, normalize_text


@dataclass
class KBMatch:
    article_id: int | None
    title: str | None
    confidence: float
    solution: str | None
    linked_team: str | None


class KBMatcherAgent:
    name = "kb_matcher"

    def run(self, context: AgentContext, articles: list[KBArticle], ticket_type: str) -> AgentResult:
        text = normalize_text(context.full_text)
        best = KBMatch(article_id=None, title=None, confidence=0.0, solution=None, linked_team=None)
        for article in articles:
            keywords = [item.strip() for item in article.keywords.split(",") if item.strip()]
            score = 0.6 * keyword_score(text, keywords) + 0.4 * jaccard_similarity(text, article.solution)
            if article.category == ticket_type:
                score += 0.15
            if score > best.confidence:
                best = KBMatch(
                    article_id=article.id,
                    title=article.title,
                    confidence=round(min(score, 0.99), 4),
                    solution=article.solution,
                    linked_team=article.linked_team,
                )
        return AgentResult(agent=self.name, output=asdict(best))
