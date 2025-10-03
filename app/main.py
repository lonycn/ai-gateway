from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from app.api.v1 import router as api_router
from app.core.config import settings
from app.core.logger import logger

# Create FastAPI app
app = FastAPI(
    title="AI Gateway",
    version="0.1.0",
    description="多模态 AI 接入网关 - 支持文本对话、语音合成(TTS)、语音识别(ASR)",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Log startup
logger.info("=" * 60)
logger.info("Starting AI Gateway application")
logger.info(f"Environment: {settings.APP_ENV}")
logger.info(f"Port: {settings.APP_PORT}")
logger.info(f"CORS Origins: {settings.CORS_ORIGINS}")
logger.info("=" * 60)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoints (must be before API router)
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}


@app.get("/api/health")
async def api_health_check():
    """API health check endpoint"""
    return {"status": "healthy", "version": "0.1.0", "service": "ai-gateway"}


@app.get("/api/docs")
async def api_docs_redirect():
    """Redirect /api/docs to /docs (Swagger UI)"""
    return RedirectResponse(url="/docs")


# Include API routes
app.include_router(api_router, prefix="/api")


# Root redirect (must be after API routes but before static mount)
@app.get("/")
async def root():
    """Redirect to demo page"""
    return RedirectResponse(url="/static/index.html")


# Mount static files LAST (so it doesn't intercept other routes)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
