from fastapi import APIRouter

from app.api.routes.analytics import router as analytics_router
from app.api.routes.health import router as health_router
from app.api.routes.kb import router as kb_router
from app.api.routes.teams import router as teams_router
from app.api.routes.tickets import router as tickets_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(tickets_router)
api_router.include_router(kb_router)
api_router.include_router(teams_router)
api_router.include_router(analytics_router)
