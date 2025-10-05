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
    file: UploadFile = File(...),
    language: str = "zh-cn",
    sample_rate: int = 16000,
    save_audio: str = "true",  # 是否保存音频到 OSS
    user_id: str = "default"
):
    """
    Speech recognition from file upload

    Upload audio file directly and optionally save to OSS
    Uses SenseVoice SDK for recorded audio recognition
    """
    try:
        # Read audio file
        audio_bytes = await file.read()

        # Determine format from filename
        format = "wav"
        file_extension = "wav"
        if file.filename:
            if file.filename.endswith(".mp3"):
                format = "mp3"
                file_extension = "mp3"
            elif file.filename.endswith(".pcm"):
                format = "pcm"
                file_extension = "pcm"

        # 上传到 OSS（必须，因为 SenseVoice 需要公开访问的 URL）
        audio_url = None
        if save_audio.lower() == "true":
            from app.services.oss_service import oss_service

            audio_url = await oss_service.upload_voice(
                audio_bytes=audio_bytes,
                user_id=user_id,
                file_extension=file_extension
            )

            if not audio_url:
                # OSS 上传失败，无法使用 SenseVoice
                from app.core.logger import logger
                logger.error("OSS 上传失败，无法进行语音识别")
                return {"success": False, "error": "OSS upload failed, cannot proceed with recognition"}

        # 如果没有启用 OSS 保存，先上传到 OSS 获取临时 URL 用于识别
        if not audio_url:
            from app.services.oss_service import oss_service
            audio_url = await oss_service.upload_voice(
                audio_bytes=audio_bytes,
                user_id=user_id,
                file_extension=file_extension
            )

        # 使用 SenseVoice SDK 进行语音识别（基于 OSS URL）
        # 将 zh-cn 转换为 zh
        lang_code = "zh" if language.startswith("zh") else language[:2]

        result = await qwen_asr.recognize_from_url(
            audio_url=audio_url,
            language=lang_code
        )

        if result.get("success"):
            return {
                "success": True,
                "result": {
                    "text": result["text"],
                    "confidence": result.get("confidence", 0.0),
                    "audioUrl": audio_url,  # OSS 访问链接
                    "filename": file.filename,
                },
            }
        else:
            return {"success": False, "error": result.get("error", "Recognition failed")}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
