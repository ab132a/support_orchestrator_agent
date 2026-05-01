import sqlite3

from app.repositories.kb_repo import KBRepository


class KBService:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.repo = KBRepository(db)

    def list_articles(self):
        return self.repo.list()
