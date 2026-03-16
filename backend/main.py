"""
RefineAI — AI-First Operating System for Oil & Gas Refinery Operations
FastAPI application entry point.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from models.database import create_tables, SessionLocal
from api.analytics import router as analytics_router
from api.workflows import router as workflows_router
from api.agents import router as agents_router
from api.reports import router as reports_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: create tables and seed database."""
    logger.info("🚀 RefineAI starting up...")
    create_tables()

    try:
        from data.seed_data import seed_database
        db = SessionLocal()
        seed_database(db)
        db.close()
    except Exception as e:
        logger.warning(f"Seed data warning: {e}")

    from services.llm_service import get_llm_service
    llm = get_llm_service()
    mode = "DEMO MODE 🟡" if llm.is_demo_mode else f"LIVE MODE 🟢 ({llm.active_provider})"
    logger.info(f"🤖 LLM Service: {mode}")
    logger.info("✅ RefineAI ready at http://localhost:8000")

    yield

    logger.info("🛑 RefineAI shutting down...")


app = FastAPI(
    title="RefineAI",
    description="AI-First Operating System for Oil & Gas Refinery Operations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
import os
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(analytics_router)
app.include_router(workflows_router)
app.include_router(agents_router)
app.include_router(reports_router)


# ── Health Check ──────────────────────────────────────────────────────────────
@app.get("/health")
def health_check():
    from services.llm_service import get_llm_service
    llm = get_llm_service()
    return {
        "status": "healthy",
        "service": "RefineAI",
        "version": "1.0.0",
        "llm_provider": llm.active_provider,
        "demo_mode": llm.is_demo_mode,
    }


@app.get("/")
def root():
    return {
        "message": "Welcome to RefineAI — AI-First Operating System for Oil & Gas Refinery Operations",
        "docs": "http://localhost:8000/docs",
        "frontend": "http://localhost:5173",
    }


# ── Exception Handlers ────────────────────────────────────────────────────────
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(status_code=404, content={"error": "Resource not found", "path": str(request.url)})


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    logger.error(f"Internal error on {request.url}: {exc}")
    return JSONResponse(status_code=500, content={"error": "Internal server error"})
