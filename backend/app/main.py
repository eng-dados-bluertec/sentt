"""FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown lifecycle."""
    yield
    # Optional: close engine on shutdown
    # from app.core.database import engine
    # await engine.dispose()


app = FastAPI(
    title="B2B WhatsApp Campaign Manager",
    description="Multi-tenant campaign management via WhatsApp Cloud API",
    version="0.1.0",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root: avoid 404 when opening backend URL in browser."""
    return {
        "message": "B2B WhatsApp Campaign Manager API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health():
    """Health check for load balancer and local verification."""
    return {"status": "ok"}


@app.get("/health/db")
async def health_db():
    """Check database connectivity."""
    from sqlalchemy import text
    from app.core.database import async_session_factory

    async with async_session_factory() as session:
        await session.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


app.include_router(api_router, prefix="/api/v1")
