"""
Voice/TTS API endpoints
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional
from app.services.qwen_service import qwen_tts, qwen_chat
from app.core.logger import logger
import io


router = APIRouter()


class VoiceRequest(BaseModel):
    """Voice synthesis request"""

    message: Optional[str] = None  # User message (will generate AI response then TTS)
    text: Optional[str] = None  # Direct text to synthesize
    useRealAI: bool = False
    streaming: bool = False
    voice: Optional[str] = None


@router.post("/voice")
async def synthesize_voice(request: VoiceRequest):
    """
    Voice synthesis endpoint

    Supports two modes:
    1. message: Generate AI response then synthesize to speech
    2. text: Direct text-to-speech conversion
    """
    logger.info(f"Voice request - useRealAI: {request.useRealAI}, has_message: {bool(request.message)}, has_text: {bool(request.text)}")
    try:
        # Determine text to synthesize
        if request.text:
            # Mode 2: Direct TTS
            text_to_synthesize = request.text
        elif request.message:
            # Mode 1: Generate AI response first, then TTS
            if request.useRealAI:
                result = await qwen_chat.chat(request.message, stream=False)
                if result.get("success"):
                    text_to_synthesize = result["response"]
                else:
                    raise HTTPException(
                        status_code=500, detail="Failed to generate AI response"
                    )
            else:
                # Mock response
                text_to_synthesize = (
                    f"这是模拟语音回复：您说了「{request.message}」。"
                )
        else:
            raise HTTPException(
                status_code=400, detail="Either 'message' or 'text' must be provided"
            )

        # Synthesize speech
        if request.useRealAI:
            # Use real Qwen TTS
            try:
                # Note: streaming parameter is used for frontend flow control,
                # but backend always uses stream=False because DashScope TTS
                # doesn't support true audio streaming (it returns URL after generation)
                audio_bytes = await qwen_tts.synthesize(
                    text=text_to_synthesize, voice=request.voice, stream=False
                )

                # Encode Chinese text in header using URL encoding
                import urllib.parse
                encoded_text = urllib.parse.quote(text_to_synthesize[:100])

                return Response(
                    content=audio_bytes,
                    media_type="audio/mpeg",
                    headers={
                        "Content-Disposition": "attachment; filename=voice.mp3",
                        "X-Text-Content": encoded_text,  # URL-encoded for HTTP header compatibility
                    },
                )
            except Exception as e:
                raise HTTPException(
                    status_code=500, detail=f"TTS synthesis failed: {str(e)}"
                )
        else:
            # Return mock audio (silent MP3)
            import urllib.parse
            encoded_text = urllib.parse.quote(text_to_synthesize[:100])

            mock_audio = generate_mock_audio()
            return Response(
                content=mock_audio,
                media_type="audio/mpeg",
                headers={
                    "Content-Disposition": "attachment; filename=voice.mp3",
                    "X-Text-Content": encoded_text,  # URL-encoded for HTTP header compatibility
                    "X-Mock-Audio": "true",
                },
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice synthesis error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


def generate_mock_audio() -> bytes:
    """Generate a minimal valid MP3 file (silence)"""
    # Minimal MP3 header for a short silent audio
    # This is a very basic MP3 frame with silence
    mp3_header = bytes.fromhex(
        "FFFB9000000000000000000000000000000000000000000000000000000000000000"
    )
    # Repeat to make it ~1 second
    return mp3_header * 50
