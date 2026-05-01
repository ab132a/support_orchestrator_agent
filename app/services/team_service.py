import sqlite3

from app.repositories.team_repo import TeamRepository


class TeamService:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.repo = TeamRepository(db)

    def list_teams(self):
        return self.repo.list()
