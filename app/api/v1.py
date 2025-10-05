"""
API v1 Router
Aggregates all API routes
"""
from fastapi import APIRouter
from app.api.routes import chat, voice, asr, websocket


router = APIRouter()

# Include all route modules
router.include_router(chat.router, tags=["chat"])
router.include_router(voice.router, tags=["voice"])
router.include_router(asr.router, tags=["asr"])
router.include_router(websocket.router, tags=["websocket"])
