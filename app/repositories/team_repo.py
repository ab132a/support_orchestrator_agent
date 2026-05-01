from __future__ import annotations

import json
import sqlite3

from app.models.team import Team


class TeamRepository:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db

    def list(self) -> list[Team]:
        rows = self.db.execute("SELECT * FROM teams ORDER BY name").fetchall()
        return [Team(id=row["id"], name=row["name"], description=row["description"], skills=json.loads(row["skills"]), business_hours=row["business_hours"]) for row in rows]

    def get_by_name(self, name: str) -> Team | None:
        row = self.db.execute("SELECT * FROM teams WHERE name = ?", (name,)).fetchone()
        if not row:
            return None
        return Team(id=row["id"], name=row["name"], description=row["description"], skills=json.loads(row["skills"]), business_hours=row["business_hours"])

    def create(self, **data) -> Team:
        cur = self.db.execute(
            "INSERT INTO teams(name, description, skills, business_hours) VALUES (?, ?, ?, ?)",
            (data["name"], data["description"], json.dumps(data["skills"], ensure_ascii=False), data["business_hours"]),
        )
        return Team(id=cur.lastrowid, name=data["name"], description=data["description"], skills=data["skills"], business_hours=data["business_hours"])
