"""
WebSocket endpoints for real-time AI chat
"""
import json
import asyncio
from typing import Dict, Any
from fastapi import WebSocket, WebSocketDisconnect, APIRouter, Query
from app.core.logger import logger
from app.services.qwen_service import QwenChatService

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
