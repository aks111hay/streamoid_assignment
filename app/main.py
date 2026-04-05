import logging

from fastapi import FastAPI

from app.api import router
from app.config import settings
from app.db.session import Base, engine
from app.logger import setup_logging
from app.models import Brand, Product  # noqa: F401 — registers all models with Base

setup_logging(settings.log_level)

logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)
logger.info("Database tables verified/created (url=%s)", settings.database_url)

app = FastAPI(
    title=settings.app_title,
    description=settings.app_description,
    version=settings.app_version,
)

app.include_router(router)

logger.info("Application '%s' v%s started", settings.app_title, settings.app_version)
