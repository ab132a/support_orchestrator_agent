import sqlite3

from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas.team import TeamRead
from app.services.team_service import TeamService

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=list[TeamRead])
def list_teams(db: sqlite3.Connection = Depends(get_db)):
    return TeamService(db).list_teams()
