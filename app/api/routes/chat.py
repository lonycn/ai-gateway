"""
Chat API endpoints
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from datetime import datetime
from app.services.qwen_service import qwen_chat
from app.core.logger import logger


router = APIRouter()


class ChatRequest(BaseModel):
    """Chat request model"""

    message: str
    useRealAI: bool = False
    timestamp: str = None


class ChatResponse(BaseModel):
    """Chat response model"""

    result: dict
    metadata: dict


@router.post("/chat")
async def chat(request: ChatRequest):
    """
    Chat endpoint (non-streaming)

    Returns AI response to user message
    """
    logger.info(f"Chat request - useRealAI: {request.useRealAI}, message: {request.message[:50]}...")
    try:
        if request.useRealAI:
            # Use real Qwen API
            result = await qwen_chat.chat(request.message, stream=False)

            if result.get("success"):
                return {
                    "result": {
                        "response": result["response"],
                        "success": True,
                        "timestamp": datetime.now().isoformat(),
                        "provider": "qwen-real",
                    },
                    "metadata": {
                        "requestId": f"req_{datetime.now().timestamp()}",
                        "useRealAI": True,
                    },
                }
            else:
                raise HTTPException(
                    status_code=500, detail=result.get("error", "AI service error")
                )
        else:
            # Mock response
            mock_response = f"这是模拟AI回复：您说了「{request.message}」。\n\n如果启用「使用真实通义千问」开关，将调用真实的通义千问API。"
            return {
                "result": {
                    "response": mock_response,
                    "success": True,
                    "timestamp": datetime.now().isoformat(),
                    "provider": "mock",
                },
                "metadata": {
                    "requestId": f"req_{datetime.now().timestamp()}",
                    "useRealAI": False,
                },
            }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """
    Chat endpoint (streaming)

    Returns streaming AI response
    """

    async def generate_stream():
        """Generate SSE stream"""
        import json
        import asyncio

        try:
            if request.useRealAI:
                # Use real Qwen API streaming
                async for chunk in await qwen_chat.chat(request.message, stream=True):
                    if chunk.get("content"):
                        # Return JSON-formatted SSE data
                        data = json.dumps({"content": chunk["content"]})
                        yield f"data: {data}\n\n".encode()
                    if chunk.get("done"):
                        yield "data: [DONE]\n\n".encode()
            else:
                # Mock streaming response
                mock_message = f"这是流式模拟回复：您的消息是「{request.message}」"

                for char in mock_message:
                    data = json.dumps({"content": char})
                    yield f"data: {data}\n\n".encode()
                    await asyncio.sleep(0.05)
                yield "data: [DONE]\n\n".encode()

        except Exception as e:
            error_msg = json.dumps({"error": str(e)})
            yield f"data: {error_msg}\n\n".encode()

    return StreamingResponse(
        generate_stream(), media_type="text/event-stream", headers={"X-Accel-Buffering": "no"}
    )
