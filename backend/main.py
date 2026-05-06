# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — FastAPI Application Entry Point
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import get_settings
from backend.models.database import init_db
from backend.models.elastic import init_elasticsearch, close_elasticsearch
from backend.api.routes import auth, search, scan, devices, stats
from backend.api.websocket import router as ws_router

settings = get_settings()

# Logging
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s │ %(name)-25s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("nexuseye")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info("🔍 NexusEye starting up...")
    
    # Init PostgreSQL
    try:
        await init_db()
        logger.info("✅ PostgreSQL initialized")
    except Exception as e:
        logger.warning(f"⚠️  PostgreSQL not available: {e}")
    
    # Init Elasticsearch
    try:
        await init_elasticsearch()
        logger.info("✅ Elasticsearch initialized")
    except Exception as e:
        logger.warning(f"⚠️  Elasticsearch not available: {e}")
    
    logger.info("🚀 NexusEye ready!")
    yield
    
    # Shutdown
    await close_elasticsearch()
    logger.info("👋 NexusEye shutting down")


# ── App ──────────────────────────────────────────────────
app = FastAPI(
    title="NexusEye",
    description="Open-source internet device search engine — Your own Shodan",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(search.router, prefix=settings.API_PREFIX)
app.include_router(scan.router, prefix=settings.API_PREFIX)
app.include_router(devices.router, prefix=settings.API_PREFIX)
app.include_router(stats.router, prefix=settings.API_PREFIX)
app.include_router(ws_router)


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@app.get("/")
async def root():
    return {
        "name": "NexusEye",
        "version": settings.APP_VERSION,
        "description": "Open-source internet device search engine",
        "docs": "/api/docs",
    }
