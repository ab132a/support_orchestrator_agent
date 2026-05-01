import sqlite3

from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas.analytics import AnalyticsSummary
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
def get_summary(db: sqlite3.Connection = Depends(get_db)):
    return AnalyticsService(db).summary()
