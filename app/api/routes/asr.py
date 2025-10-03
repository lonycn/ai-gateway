"""
ASR (Automatic Speech Recognition) API endpoints
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional
from app.services.qwen_service import qwen_asr
import base64


router = APIRouter()


class ASRRequest(BaseModel):
    """ASR recognition request"""

    audioData: str  # Base64 encoded audio
    language: str = "zh-cn"
    format: str = "wav"
    sampleRate: int = 16000


class ASRResponse(BaseModel):
    """ASR recognition response"""

    success: bool
    result: Optional[dict] = None
    error: Optional[str] = None


@router.post("/asr/recognize", response_model=ASRResponse)
async def recognize_speech(request: ASRRequest):
    """
    Speech recognition endpoint

    Accepts base64 encoded audio and returns transcription
    """
    try:
        # Call Qwen ASR service
        result = await qwen_asr.recognize(
            audio_data=request.audioData,
            format=request.format,
            sample_rate=request.sampleRate,
        )

        if result.get("success"):
            return ASRResponse(
                success=True,
                result={"text": result["text"], "confidence": result.get("confidence", 0.0)},
            )
        else:
            return ASRResponse(success=False, error=result.get("error", "Recognition failed"))

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/asr/upload")
async def recognize_upload(
    file: UploadFile = File(...), language: str = "zh-cn", sample_rate: int = 16000
):
    """
    Speech recognition from file upload

    Upload audio file directly
    """
    try:
        # Read audio file
        audio_bytes = await file.read()

        # Convert to base64
        audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

        # Determine format from filename
        format = "wav"
        if file.filename:
            if file.filename.endswith(".mp3"):
                format = "mp3"
            elif file.filename.endswith(".pcm"):
                format = "pcm"

        # Call ASR service
        result = await qwen_asr.recognize(
            audio_data=audio_base64, format=format, sample_rate=sample_rate
        )

        if result.get("success"):
            return {
                "success": True,
                "result": {
                    "text": result["text"],
                    "confidence": result.get("confidence", 0.0),
                    "filename": file.filename,
                },
            }
        else:
            return {"success": False, "error": result.get("error", "Recognition failed")}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
