from __future__ import annotations

import sqlite3

from app.models.kb_article import KBArticle


class KBRepository:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db

    def list(self) -> list[KBArticle]:
        rows = self.db.execute("SELECT * FROM kb_articles ORDER BY id").fetchall()
        return [KBArticle(**dict(row)) for row in rows]

    def create(self, **data) -> KBArticle:
        cur = self.db.execute(
            "INSERT INTO kb_articles(title, category, keywords, solution, linked_team, source) VALUES (?, ?, ?, ?, ?, ?)",
            (data["title"], data["category"], data["keywords"], data["solution"], data["linked_team"], data.get("source", "internal_kb")),
        )
        return KBArticle(id=cur.lastrowid, **data)
