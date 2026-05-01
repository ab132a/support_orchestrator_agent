from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from app.repositories.kb_repo import KBRepository
from app.repositories.team_repo import TeamRepository

BASE_DIR = Path(__file__).resolve().parents[2]
SEED_DIR = BASE_DIR / "seed"


class BootstrapService:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db
        self.team_repo = TeamRepository(db)
        self.kb_repo = KBRepository(db)

    def seed_if_needed(self) -> None:
        if not self.team_repo.list():
            teams = json.loads((SEED_DIR / "teams.json").read_text(encoding="utf-8"))
            for item in teams:
                self.team_repo.create(**item)
        if not self.kb_repo.list():
            articles = json.loads((SEED_DIR / "kb_articles.json").read_text(encoding="utf-8"))
            for item in articles:
                self.kb_repo.create(**item)
        self.db.commit()
