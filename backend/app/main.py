from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
from pathlib import Path

from app.core.config import settings
from app.core.database import engine, Base
from sqlalchemy import text
from app.api.v1.router import api_router
from app.core.middleware import setup_middleware
from app.core.exceptions import setup_exception_handlers

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create uploads directory
uploads_dir = Path("uploads")
uploads_dir.mkdir(exist_ok=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("Starting Family Finance API")
    
    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Lightweight dev migration: ensure goal_id exists on transactions when using SQLite
        try:
            driver = engine.url.get_backend_name()
            if driver.startswith("sqlite"):
                res = await conn.exec_driver_sql("PRAGMA table_info(transactions)")
                cols = [row[1] for row in res.fetchall()]
                if "goal_id" not in cols:
                    # Add as TEXT to store UUID string in SQLite
                    await conn.exec_driver_sql("ALTER TABLE transactions ADD COLUMN goal_id TEXT")
                    logger.info("Applied SQLite migration: added goal_id to transactions")
        except Exception as e:
            logger.warning(f"SQLite migration check failed: {e}")
    
    yield
    
    logger.info("Shutting down Family Finance API")

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Family Finance Management API with offline-first architecture",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware (register early so it wraps the whole app)
# In development, allow any origin (no credentials) so Flutter Web on random localhost ports works
if settings.ENVIRONMENT.lower() == "development":
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
    )
    
    # Ensure CORS headers are present on all responses (including errors)
    @app.middleware("http")
    async def ensure_cors_headers(request, call_next):
        response = await call_next(request)
        origin = request.headers.get("origin")
        # For dev, reflect origin if present, else wildcard. Force-set to ensure presence on errors.
        response.headers["Access-Control-Allow-Origin"] = origin or "*"
        response.headers["Vary"] = "Origin"
        # Helpful for some proxies/tools
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
        requested_headers = request.headers.get("access-control-request-headers")
        response.headers["Access-Control-Allow-Headers"] = requested_headers or "*"
        response.headers["Access-Control-Expose-Headers"] = "*"
        return response
else:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.BACKEND_CORS_ORIGINS,
        allow_origin_regex=None,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

# Setup middleware (runs inside CORS so preflight still gets headers)
setup_middleware(app)

# Setup exception handlers
setup_exception_handlers(app)

# Static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Ensure CORS preflight succeeds universally
@app.options("/{full_path:path}")
async def preflight_handler(full_path: str):
    from fastapi import Response
    # Include permissive CORS headers for development
    headers = {}
    if settings.ENVIRONMENT.lower() == "development":
        headers = {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "*",
            "Access-Control-Max-Age": "600",
        }
    return Response(status_code=204, headers=headers)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Family Finance Management API",
        "version": settings.VERSION,
        "docs": "/docs",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.ENVIRONMENT == "development" else False,
        log_level="info"
    )