from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.config import get_settings
from app.database import get_connection, init_db
from app.logging_config import configure_logging
from app.services.bootstrap_service import BootstrapService

settings = get_settings()
configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    if settings.auto_seed_demo:
        conn = get_connection()
        try:
            BootstrapService(conn).seed_if_needed()
        finally:
            conn.close()
    yield


app = FastAPI(title=settings.app_name, version="2.0.0", lifespan=lifespan)
app.include_router(api_router)
