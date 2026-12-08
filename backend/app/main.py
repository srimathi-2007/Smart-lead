"""SmartLead AI FastAPI application entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.v1.api import api_router
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.database.session import init_db
from backend.app.middleware.error_handler import register_exception_handlers


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Initializing SmartLead AI database schema...")
    init_db()
    yield
    logger.info("Shutting down SmartLead AI backend.")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Real-Time Lead Scoring and Conversion Prediction Platform for X Education",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}
