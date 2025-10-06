"""
WebSocket endpoints for real-time AI chat and ASR
"""
import json
import asyncio
from typing import Dict, Any
from fastapi import WebSocket, WebSocketDisconnect, APIRouter, Query
from app.core.logger import logger
from app.services.qwen_service import QwenChatService, qwen_asr
import base64

router = APIRouter()

# Active WebSocket connections
active_connections: Dict[str, WebSocket] = {}


class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, connection_id: str):
        """接受 WebSocket 连接"""
        await websocket.accept()
        self.active_connections[connection_id] = websocket
        logger.info(f"WebSocket connected: {connection_id}")

    def disconnect(self, connection_id: str):
        """断开 WebSocket 连接"""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
            logger.info(f"WebSocket disconnected: {connection_id}")

    async def send_message(self, connection_id: str, message: Dict[str, Any]):
        """发送消息到指定连接"""
        websocket = self.active_connections.get(connection_id)
        if websocket:
            await websocket.send_json(message)

    async def send_text(self, connection_id: str, text: str):
        """发送文本消息"""
        websocket = self.active_connections.get(connection_id)
        if websocket:
            await websocket.send_text(text)


manager = ConnectionManager()


@router.websocket("/ws/chat")
async def websocket_chat_endpoint(
    websocket: WebSocket,
    token: str = Query(None),
    agentId: str = Query("qwen-turbo"),
    historyId: str = Query(None)
):
    """
    WebSocket 实时对话端点

    URL: ws://localhost:8808/api/ws/chat?token=xxx&agentId=qwen-turbo

    消息格式:
    - 客户端发送: {"type": "message", "content": "用户消息"}
    - 服务端响应: {"type": "ai_response", "content": "AI回复", "done": false}
    - 心跳: {"type": "ping"} / {"type": "pong"}
    """
    # 生成连接ID
    import time
    connection_id = f"ws_{int(time.time() * 1000)}_{historyId or 'default'}"

    await manager.connect(websocket, connection_id)
    qwen_service = QwenChatService()

    try:
        # 发送连接成功消息
        await manager.send_message(connection_id, {
            "type": "connected",
            "connectionId": connection_id,
            "agentId": agentId,
            "message": "WebSocket连接成功"
        })

        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            logger.info(f"[{connection_id}] 收到消息: {data[:200]}...")  # 日志：记录收到的消息

            try:
                message = json.loads(data)
                msg_type = message.get("type")
                logger.info(f"[{connection_id}] 消息类型: {msg_type}")

                # 处理心跳
                if msg_type == "ping":
                    logger.debug(f"[{connection_id}] 处理心跳")
                    await manager.send_message(connection_id, {
                        "type": "pong",
                        "timestamp": int(time.time() * 1000)
                    })
                    continue

                # 处理对话消息 - 支持多种消息类型
                # 前端可能发送 "message" 或 "ai_chat"
                if msg_type in ["message", "ai_chat"]:
                    # 尝试从不同位置提取消息内容
                    user_message = None

                    # 格式1: {type: "message", content: "xxx"}
                    if message.get("content"):
                        user_message = message.get("content")
                        logger.info(f"[{connection_id}] 提取消息 (格式1-直接content): {user_message[:50]}...")

                    # 格式2: {type: "ai_chat", payload: {content: "xxx"}}
                    elif message.get("payload", {}).get("content"):
                        user_message = message["payload"]["content"]
                        logger.info(f"[{connection_id}] 提取消息 (格式2-payload.content): {user_message[:50]}...")

                    if not user_message:
                        logger.warning(f"[{connection_id}] 消息内容为空")
                        await manager.send_message(connection_id, {
                            "type": "error",
                            "error": "消息内容为空"
                        })
                        continue

                    logger.info(f"[{connection_id}] 开始处理用户消息: {user_message[:100]}...")

                    # 发送开始响应标记
                    logger.info(f"[{connection_id}] 发送 ai_response_start")
                    await manager.send_message(connection_id, {
                        "type": "ai_response_start",
                        "timestamp": int(time.time() * 1000)
                    })

                    # 流式生成AI回复
                    full_response = ""
                    chunk_count = 0
                    logger.info(f"[{connection_id}] 开始流式生成AI响应...")

                    async for chunk in qwen_service.stream_chat(user_message):
                        if chunk:
                            chunk_count += 1
                            full_response += chunk
                            await manager.send_message(connection_id, {
                                "type": "ai_response",
                                "content": chunk,
                                "fullContent": full_response,
                                "done": False
                            })

                            # 每10个块记录一次日志
                            if chunk_count % 10 == 0:
                                logger.debug(f"[{connection_id}] 已发送 {chunk_count} 个块，累计: {len(full_response)} 字符")

                            # 小延迟以模拟流式输出效果
                            await asyncio.sleep(0.01)

                    # 发送完成标记
                    logger.info(f"[{connection_id}] AI响应完成，共 {chunk_count} 个块，总长度: {len(full_response)} 字符")
                    await manager.send_message(connection_id, {
                        "type": "ai_response",
                        "content": "",
                        "fullContent": full_response,
                        "done": True,
                        "timestamp": int(time.time() * 1000)
                    })

                else:
                    # 未知消息类型
                    logger.warning(f"[{connection_id}] 未知消息类型: {msg_type}")
                    await manager.send_message(connection_id, {
                        "type": "error",
                        "error": f"不支持的消息类型: {msg_type}"
                    })

            except json.JSONDecodeError:
                await manager.send_message(connection_id, {
                    "type": "error",
                    "error": "无效的JSON格式"
                })
            except Exception as e:
                logger.error(f"处理消息时出错: {e}")
                await manager.send_message(connection_id, {
                    "type": "error",
                    "error": str(e)
                })

    except WebSocketDisconnect:
        manager.disconnect(connection_id)
        logger.info(f"客户端主动断开连接: {connection_id}")
    except Exception as e:
        logger.error(f"WebSocket错误: {e}")
        manager.disconnect(connection_id)


@router.websocket("/ws/asr")
async def websocket_asr_endpoint(
    websocket: WebSocket,
    format: str = Query("pcm"),
    sampleRate: int = Query(16000),
    language: str = Query("zh")
):
    """
    WebSocket 实时语音识别端点

    URL: ws://localhost:8808/api/ws/asr?format=pcm&sampleRate=16000&language=zh

    消息格式:
    - 客户端发送音频帧: {"type": "audio_frame", "data": "base64编码的音频数据"}
    - 服务端推送识别结果: {"type": "asr_result", "text": "识别文本", "full_text": "完整文本", "is_final": false}
    - 开始识别: {"type": "start"}
    - 停止识别: {"type": "stop"}
    """
    import time
    connection_id = f"asr_{int(time.time() * 1000)}"

    await websocket.accept()
    logger.info(f"[{connection_id}] ASR WebSocket 连接已建立")

    # 创建实时识别实例
    recognition = None

    try:
        # 发送连接成功消息
        await websocket.send_json({
            "type": "connected",
            "connectionId": connection_id,
            "format": format,
            "sampleRate": sampleRate,
            "message": "ASR WebSocket 连接成功"
        })

        while True:
            # 接收客户端消息
            data = await websocket.receive()

            # 处理文本消息（控制命令）
            if "text" in data:
                try:
                    message = json.loads(data["text"])
                    msg_type = message.get("type")

                    if msg_type == "start":
                        # 开始识别
                        logger.info(f"[{connection_id}] 开始实时识别")
                        language_hints = [language] if language != "auto" else None

                        recognition = qwen_asr.create_realtime_recognition(
                            websocket=websocket,
                            connection_id=connection_id,
                            format=format,
                            sample_rate=sampleRate,
                            language_hints=language_hints
                        )

                        # 启动识别（在线程池中执行）
                        loop = asyncio.get_event_loop()
                        await loop.run_in_executor(None, recognition.start)

                        await websocket.send_json({
                            "type": "started",
                            "message": "识别已启动"
                        })

                    elif msg_type == "stop":
                        # 停止识别
                        logger.info(f"[{connection_id}] 停止实时识别")
                        if recognition:
                            loop = asyncio.get_event_loop()
                            await loop.run_in_executor(None, recognition.stop)

                        await websocket.send_json({
                            "type": "stopped",
                            "message": "识别已停止"
                        })

                    elif msg_type == "audio_frame":
                        # 接收音频帧（base64编码）
                        audio_data = message.get("data")
                        if audio_data and recognition:
                            # 解码 base64
                            audio_bytes = base64.b64decode(audio_data)

                            # 发送音频数据到识别器
                            loop = asyncio.get_event_loop()
                            await loop.run_in_executor(None, recognition.send_audio_frame, audio_bytes)

                except json.JSONDecodeError:
                    logger.warning(f"[{connection_id}] 无效的 JSON 格式")
                except Exception as e:
                    logger.error(f"[{connection_id}] 处理消息错误: {e}", exc_info=True)
                    await websocket.send_json({
                        "type": "error",
                        "error": str(e)
                    })

            # 处理二进制消息（原始音频数据）
            elif "bytes" in data:
                if recognition:
                    audio_bytes = data["bytes"]
                    # 发送音频数据到识别器
                    loop = asyncio.get_event_loop()
                    await loop.run_in_executor(None, recognition.send_audio_frame, audio_bytes)

    except WebSocketDisconnect:
        logger.info(f"[{connection_id}] ASR 客户端主动断开连接")
    except Exception as e:
        logger.error(f"[{connection_id}] ASR WebSocket 错误: {e}", exc_info=True)
    finally:
        # 清理识别实例
        if recognition:
            try:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, recognition.stop)
            except Exception as e:
                logger.error(f"[{connection_id}] 停止识别失败: {e}")

        logger.info(f"[{connection_id}] ASR WebSocket 连接已关闭")
