from dataclasses import dataclass


@dataclass
class KBArticle:
    id: int
    title: str
    category: str
    keywords: str
    solution: str
    linked_team: str
    source: str
