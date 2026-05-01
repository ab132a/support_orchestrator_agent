import sqlite3

from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas.kb import KBArticleRead
from app.services.kb_service import KBService

router = APIRouter(prefix="/kb", tags=["knowledge-base"])


@router.get("/articles", response_model=list[KBArticleRead])
def list_articles(db: sqlite3.Connection = Depends(get_db)):
    return KBService(db).list_articles()
