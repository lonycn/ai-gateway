"""
Qwen (通义千问) Service Integration
Supports chat, TTS, and ASR功能
"""

import httpx
import json
import base64
import asyncio
from typing import AsyncGenerator, Optional
from app.core.config import settings
from app.core.logger import logger

# Import DashScope SDK for TTS and ASR
import dashscope
from dashscope.audio.tts import SpeechSynthesizer as SambertSynthesizer
from dashscope.audio.tts_v2 import SpeechSynthesizer as CosyVoiceSynthesizer
from dashscope.audio.asr import Recognition, RecognitionCallback, RecognitionResult
import requests


class QwenChatService:
    """Qwen Chat Service"""

    def __init__(self):
        self.api_key = settings.QWEN_API_KEY
        self.endpoint = (
            "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        )
        self.model = settings.QWEN_CHAT_MODEL
        self.system_prompt = settings.QWEN_SYSTEM_PROMPT

    def _build_messages(self, user_message: str) -> list[dict]:
        """构建消息列表，包含系统提示词（如果配置）"""
        messages = []

        # 添加系统提示词（如果配置了）
        if self.system_prompt:
            messages.append({
                "role": "system",
                "content": self.system_prompt
            })

        # 添加用户消息
        messages.append({
            "role": "user",
            "content": user_message
        })

        return messages

    async def chat(self, message: str, stream: bool = False) -> dict | AsyncGenerator:
        """Send chat message to Qwen"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        # 构建消息列表（包含系统提示词）
        messages = self._build_messages(message)

        payload = {
            "model": self.model,
            "input": {"messages": messages},
            "parameters": {"result_format": "message", "incremental_output": stream},
        }

        if stream:
            return self._chat_stream(headers, payload)
        else:
            return await self._chat_regular(headers, payload)

    async def stream_chat(self, message: str) -> AsyncGenerator[str, None]:
        """
        流式聊天 - 专门为 WebSocket 使用
        Returns: AsyncGenerator yielding text chunks
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-DashScope-SSE": "enable",
        }

        # 构建消息列表（包含系统提示词）
        messages = self._build_messages(message)

        payload = {
            "model": self.model,
            "input": {"messages": messages},
            "parameters": {"result_format": "message", "incremental_output": True},
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST", self.endpoint, headers=headers, json=payload
            ) as response:
                response.raise_for_status()

                async for line in response.aiter_lines():
                    if line.startswith("data:"):
                        try:
                            json_str = line[5:].strip()
                            if json_str:
                                data = json.loads(json_str)
                                if "output" in data and "choices" in data["output"]:
                                    content = data["output"]["choices"][0]["message"]["content"]
                                    yield content
                        except json.JSONDecodeError:
                            continue

    async def _chat_regular(self, headers: dict, payload: dict) -> dict:
        """Regular chat (non-streaming)"""
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(self.endpoint, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()

            # Extract response text
            if "output" in data and "choices" in data["output"]:
                text = data["output"]["choices"][0]["message"]["content"]
                return {"success": True, "response": text, "raw": data}
            else:
                return {"success": False, "error": "Invalid response format", "raw": data}

    async def _chat_stream(self, headers: dict, payload: dict) -> AsyncGenerator:
        """Streaming chat"""
        # Add required streaming headers
        stream_headers = {
            **headers,
            "X-DashScope-SSE": "enable",
        }

        logger.info(f"Stream Request - Endpoint: {self.endpoint}")
        logger.debug(f"Stream Request - Payload: {json.dumps(payload, ensure_ascii=False)}")

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream(
                    "POST", self.endpoint, headers=stream_headers, json=payload
                ) as response:
                    # Check if response is successful
                    if response.status_code != 200:
                        error_text = await response.aread()
                        error_msg = error_text.decode()
                        logger.error(f"DashScope API Error: {response.status_code} - {error_msg}")
                        raise httpx.HTTPStatusError(
                            f"DashScope API Error ({response.status_code}): {error_msg}",
                            request=response.request,
                            response=response,
                        )

                    response.raise_for_status()
                    logger.info("Stream response started successfully")

                    async for line in response.aiter_lines():
                        if line.startswith("data:"):
                            try:
                                json_str = line[5:].strip()
                                if json_str:
                                    data = json.loads(json_str)
                                    if "output" in data and "choices" in data["output"]:
                                        content = data["output"]["choices"][0]["message"]["content"]
                                        logger.debug(f"Stream chunk: {content[:50]}...")
                                        yield {"content": content, "done": False}
                            except json.JSONDecodeError as e:
                                logger.warning(f"JSON decode error: {e}, line: {line}")
                                continue

                    logger.info("Stream completed")
                    yield {"content": "", "done": True}

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP Status Error: {e}", exc_info=True)
            raise
        except Exception as e:
            logger.error(f"Stream error: {type(e).__name__}: {e}", exc_info=True)
            raise


class QwenTTSService:
    """Qwen TTS (Text-to-Speech) Service - using DashScope Python SDK"""

    # Qwen3-TTS voices (17 voices with multilingual support)
    QWEN3_TTS_VOICES = [
        "Cherry",
        "Ethan",
        "Nofish",
        "Jennifer",
        "Ryan",
        "Katerina",
        "Elias",
        "Jada",
        "Dylan",
        "Sunny",
        "Li",
        "Marcus",
        "Roy",
        "Peter",
        "Rocky",
        "Chelsie",
        "Serena",
    ]

    # CosyVoice model to voice mapping
    COSYVOICE_VOICES = {
        "cosyvoice-v2": "longxiaochun_v2",
        "cosyvoice-v3": "longxiaochun_v3",
        "cosyvoice-v3-plus": "longxiaochun_v3",
    }

    def __init__(self):
        # Set API key for dashscope SDK
        dashscope.api_key = settings.effective_tts_api_key

        # Default: Qwen3-TTS with Cherry voice
        self.default_model = "qwen3-tts-flash"
        self.default_voice = "Cherry"

        logger.info(
            f"TTS Service initialized - Default Model: {self.default_model}, Voice: {self.default_voice}"
        )

    async def synthesize(
        self, text: str, voice: Optional[str] = None, format: str = "mp3", stream: bool = False
    ) -> bytes:
        """
        Synthesize text to speech using DashScope Python SDK
        Supports Qwen3-TTS (MultiModal), CosyVoice (tts_v2), and Sambert (tts) models

        Args:
            text: Text to synthesize
            voice: Voice name or Model name
                - Qwen3-TTS: voice names (Cherry, Ethan, etc.)
                - Sambert: model names (sambert-zhichu-v1, etc.)
                - CosyVoice: model names (cosyvoice-v2, cosyvoice-v3)
            format: Audio format (mp3, wav, etc.)

        Returns:
            Audio data as bytes
        """
        # Determine voice/model to use
        voice_to_use = voice if voice else self.default_voice

        logger.info(f"TTS SDK Request - Voice/Model: {voice_to_use}, Format: {format}")
        logger.info(f"TTS SDK Request - Text: {text[:100]}...")

        try:
            loop = asyncio.get_event_loop()

            # Check if it's Qwen3-TTS voice (default and preferred)
            if voice_to_use in self.QWEN3_TTS_VOICES:
                # Qwen3-TTS: Use MultiModalConversation API
                logger.info(f"Using Qwen3-TTS API - Model: qwen3-tts-flash, Voice: {voice_to_use}")

                def _call_qwen3_tts():
                    response = dashscope.MultiModalConversation.call(
                        model="qwen3-tts-flash",
                        api_key=dashscope.api_key,
                        text=text,
                        voice=voice_to_use,
                        language_type="Chinese",
                        stream=stream,
                    )

                    # Log response structure for debugging
                    logger.debug(f"TTS Response type: {type(response)}")
                    logger.debug(f"TTS Response attributes: {dir(response)}")
                    if hasattr(response, "output"):
                        logger.debug(f"TTS Response.output attributes: {dir(response.output)}")

                    # Get audio URL from response
                    if hasattr(response, "output") and hasattr(response.output, "audio"):
                        audio_url = response.output.audio.url
                        logger.info(f"Got audio URL from Qwen3-TTS: {audio_url}")
                        # Download audio from URL
                        audio_response = requests.get(audio_url, timeout=30)
                        audio_response.raise_for_status()
                        return audio_response.content
                    else:
                        logger.error(f"Qwen3-TTS response structure: {response}")
                        raise ValueError("No audio URL in Qwen3-TTS response")

                audio_data = await loop.run_in_executor(None, _call_qwen3_tts)

            # Check if it's CosyVoice model
            elif voice_to_use.startswith("cosyvoice"):
                voice_name = self.COSYVOICE_VOICES.get(voice_to_use)
                if not voice_name:
                    raise ValueError(f"Unsupported CosyVoice model: {voice_to_use}")

                logger.info(f"Using CosyVoice API - Model: {voice_to_use}, Voice: {voice_name}")

                def _call_cosyvoice():
                    synthesizer = CosyVoiceSynthesizer(model=voice_to_use, voice=voice_name)
                    return synthesizer.call(text)

                audio_data = await loop.run_in_executor(None, _call_cosyvoice)

            # Otherwise, assume it's Sambert model
            else:
                logger.info(f"Using Sambert API - Model: {voice_to_use}")

                def _call_sambert():
                    result = SambertSynthesizer.call(model=voice_to_use, text=text, format=format)
                    return result.get_audio_data()

                audio_data = await loop.run_in_executor(None, _call_sambert)

            if audio_data is None or len(audio_data) == 0:
                logger.error("TTS SDK returned None or empty data")
                raise ValueError("TTS SDK synthesis failed: No audio data returned")

            logger.info(f"TTS SDK Success - Audio size: {len(audio_data)} bytes")
            return audio_data

        except Exception as e:
            logger.error(f"TTS SDK Error: {type(e).__name__}: {e}", exc_info=True)
            raise ValueError(f"TTS SDK synthesis failed: {str(e)}")


class RealtimeASRCallback(RecognitionCallback):
    """实时语音识别回调处理器"""

    def __init__(self, websocket=None, connection_id=""):
        self.websocket = websocket
        self.connection_id = connection_id
        self.full_text = ""

    async def on_open(self):
        """连接打开"""
        logger.info(f"[{self.connection_id}] ASR 连接已打开")

    async def on_close(self):
        """连接关闭"""
        logger.info(f"[{self.connection_id}] ASR 连接已关闭")

    async def on_event(self, result: RecognitionResult):
        """接收识别事件"""
        try:
            sentence = result.get_sentence()
            if sentence:
                # 提取文本
                text = ""
                if isinstance(sentence, dict):
                    text = sentence.get("text", "")
                elif isinstance(sentence, str):
                    text = sentence

                if text:
                    logger.info(f"[{self.connection_id}] ASR 识别: {text}")
                    self.full_text += text

                    # 推送识别结果到前端
                    if self.websocket:
                        await self.websocket.send_json({
                            "type": "asr_result",
                            "text": text,
                            "full_text": self.full_text,
                            "is_final": result.is_sentence_end()
                        })
        except Exception as e:
            logger.error(f"[{self.connection_id}] ASR 回调错误: {e}", exc_info=True)


class QwenASRService:
    """Qwen ASR (Automatic Speech Recognition) Service - using DashScope SDK"""

    def __init__(self):
        # Set API key for dashscope SDK
        dashscope.api_key = settings.effective_asr_api_key

        # Default model for streaming: paraformer-realtime-v2
        # Default model for recorded files: sensevoice-v1
        self.streaming_model = "paraformer-realtime-v2"
        self.recorded_model = "sensevoice-v1"

        logger.info(f"ASR Service initialized - Streaming Model: {self.streaming_model}, Recorded Model: {self.recorded_model}")

    async def recognize(
        self,
        audio_data: str,
        format: str = "wav",
        sample_rate: int = 16000,
        model: Optional[str] = None,
        language_hints: Optional[list] = None,
    ) -> dict:
        """
        Recognize speech from audio data (base64 encoded)

        Args:
            audio_data: Base64 encoded audio data
            format: Audio format (wav, pcm, mp3, etc.)
            sample_rate: Sampling rate (8000, 16000)
            model: Model name (default: paraformer-realtime-v2)
            language_hints: Language hints (e.g., ['zh', 'en']) - only for paraformer-realtime-v2

        Returns:
            Dict with success, text, and confidence
        """
        model_to_use = model if model else self.default_model

        logger.info(
            f"ASR SDK Request - Model: {model_to_use}, Format: {format}, Rate: {sample_rate}"
        )

        try:
            # Decode base64 audio data
            import base64
            import tempfile
            import os

            audio_bytes = base64.b64decode(audio_data)

            # Write to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{format}") as temp_file:
                temp_file.write(audio_bytes)
                temp_path = temp_file.name

            try:
                # Call Recognition SDK in thread pool
                loop = asyncio.get_event_loop()

                def _call_recognition():
                    # Create recognition instance
                    recognition_args = {
                        "model": model_to_use,
                        "format": format,
                        "sample_rate": sample_rate,
                        "callback": None,  # Synchronous mode
                    }

                    # Add language_hints only for paraformer-realtime-v2
                    if model_to_use == "paraformer-realtime-v2" and language_hints:
                        recognition_args["language_hints"] = language_hints

                    recognition = Recognition(**recognition_args)

                    # Call with audio file
                    result = recognition.call(temp_path)

                    return result

                result = await loop.run_in_executor(None, _call_recognition)

                # Check result
                if result.status_code == 200:
                    sentence = result.get_sentence()

                    # 调试：输出原始结果
                    logger.info(f"ASR SDK Sentence Type: {type(sentence)}, Value: {sentence}")

                    # Extract text from sentence
                    text = ""
                    if isinstance(sentence, dict):
                        text = sentence.get("text", "")
                    elif isinstance(sentence, list) and len(sentence) > 0:
                        # Combine all sentence segments
                        text = " ".join([s.get("text", "") for s in sentence if "text" in s])
                    elif sentence is not None:
                        text = str(sentence)
                    # If sentence is None or empty, text remains ""

                    logger.info(f"ASR SDK Success - Text: '{text}' (length: {len(text)})")

                    return {
                        "success": True,
                        "text": text,
                        "confidence": 0.95,  # SDK doesn't provide confidence for file-based recognition
                    }
                else:
                    error_msg = f"ASR failed: {result.message}"
                    logger.error(error_msg)
                    return {"success": False, "error": error_msg}

            finally:
                # Clean up temporary file
                if os.path.exists(temp_path):
                    os.unlink(temp_path)

        except Exception as e:
            logger.error(f"ASR SDK Error: {type(e).__name__}: {e}", exc_info=True)
            return {"success": False, "error": f"ASR recognition failed: {str(e)}"}

    def _clean_sensevoice_tags(self, text: str) -> str:
        """
        清理 SenseVoice 的特殊事件检测标记

        SenseVoice 支持事件检测标记：
        - <|BGM|> / <|/BGM|> - 背景音乐
        - <|Speech|> / <|/Speech|> - 语音
        - <|Applause|> / <|/Applause|> - 掌声
        - <|Laughter|> / <|/Laughter|> - 笑声
        等等...
        """
        import re

        # 移除所有 SenseVoice 事件标记 <|...|> 和 <|/...|>
        cleaned_text = re.sub(r'<\|[^|]+\|>', '', text)

        # 移除多余的空格
        cleaned_text = ' '.join(cleaned_text.split())

        return cleaned_text.strip()

    async def recognize_from_url(
        self,
        audio_url: str,
        language: str = "auto",
        model: Optional[str] = None,
    ) -> dict:
        """
        Recognize speech from audio file URL using SenseVoice SDK

        Args:
            audio_url: Publicly accessible audio file URL (http/https)
            language: Language hint (auto, zh, en, ja, ko, etc.)
            model: Model name (default: sensevoice-v1)

        Returns:
            Dict with success, text, and confidence
        """
        from dashscope.audio.asr import Transcription

        model_to_use = model if model else self.recorded_model

        logger.info(f"SenseVoice ASR Request - Model: {model_to_use}, URL: {audio_url}, Language: {language}")

        try:
            loop = asyncio.get_event_loop()

            def _call_sensevoice():
                # Submit transcription task
                task_response = Transcription.async_call(
                    model=model_to_use,
                    file_urls=[audio_url],
                    language_hints=[language] if language != "auto" else None
                )

                if task_response.status_code != 200:
                    raise ValueError(f"Task submission failed: {task_response.message}")

                # Wait for task completion
                transcribe_response = Transcription.wait(task=task_response.output.task_id)

                if transcribe_response.status_code != 200:
                    raise ValueError(f"Transcription failed: {transcribe_response.message}")

                return transcribe_response

            response = await loop.run_in_executor(None, _call_sensevoice)

            # Extract transcription results
            if hasattr(response, 'output') and hasattr(response.output, 'results'):
                results = response.output.results

                if results and len(results) > 0:
                    # Get first result (we only sent one file)
                    result = results[0]

                    logger.info(f"SenseVoice Result Type: {type(result)}, Value: {result}")

                    # SenseVoice returns a dict-like object with transcription_url
                    transcription_url = None
                    if isinstance(result, dict):
                        transcription_url = result.get('transcription_url')
                    elif hasattr(result, 'transcription_url'):
                        transcription_url = result.transcription_url

                    if transcription_url:
                        # Download transcription from URL
                        logger.info(f"Downloading transcription from: {transcription_url}")
                        trans_response = requests.get(transcription_url, timeout=10)
                        trans_response.raise_for_status()
                        trans_data = trans_response.json()

                        logger.info(f"Transcription data: {trans_data}")

                        # Extract text from transcription (multiple possible formats)
                        text = ""
                        if isinstance(trans_data, dict):
                            # Try different possible keys
                            text = trans_data.get('transcription') or \
                                   trans_data.get('text') or \
                                   trans_data.get('result') or \
                                   trans_data.get('content') or ""

                            # If still no text, check for transcripts array
                            if not text and 'transcripts' in trans_data:
                                transcripts = trans_data['transcripts']
                                if transcripts and len(transcripts) > 0:
                                    text = transcripts[0].get('text', '')

                        if not text:
                            logger.error(f"Could not extract text from transcription data: {trans_data}")
                            return {"success": False, "error": "Could not extract text from transcription"}

                        # 清理 SenseVoice 特殊标记
                        text = self._clean_sensevoice_tags(text)
                    else:
                        # Fallback: try to get text directly
                        if isinstance(result, dict):
                            text = result.get('text', '')
                        elif hasattr(result, 'text'):
                            text = result.text
                        else:
                            logger.error(f"No transcription_url found in result: {result}")
                            return {"success": False, "error": "No transcription URL in result"}

                    logger.info(f"SenseVoice Success - Text: '{text}' (length: {len(text)})")

                    return {
                        "success": True,
                        "text": text,
                        "confidence": 0.95,  # SenseVoice doesn't provide confidence scores
                    }
                else:
                    logger.error("SenseVoice: No results in response")
                    return {"success": False, "error": "No transcription results"}
            else:
                logger.error(f"SenseVoice: Unexpected response structure: {response}")
                return {"success": False, "error": "Invalid response structure"}

        except Exception as e:
            logger.error(f"SenseVoice ASR Error: {type(e).__name__}: {e}", exc_info=True)
            return {"success": False, "error": f"SenseVoice recognition failed: {str(e)}"}

    def create_realtime_recognition(
        self,
        websocket=None,
        connection_id: str = "",
        format: str = "pcm",
        sample_rate: int = 16000,
        language_hints: list = None
    ) -> Recognition:
        """
        创建实时语音识别实例

        Args:
            websocket: WebSocket 连接对象
            connection_id: 连接ID
            format: 音频格式 (pcm, wav, mp3)
            sample_rate: 采样率 (8000, 16000)
            language_hints: 语言提示 (e.g., ['zh', 'en'])

        Returns:
            Recognition 实例
        """
        logger.info(f"[{connection_id}] 创建实时识别实例 - Model: {self.streaming_model}, Format: {format}, Rate: {sample_rate}")

        # 创建回调处理器
        callback = RealtimeASRCallback(websocket=websocket, connection_id=connection_id)

        # 创建识别实例
        recognition_args = {
            "model": self.streaming_model,
            "format": format,
            "sample_rate": sample_rate,
            "callback": callback,
        }

        # 添加语言提示
        if language_hints:
            recognition_args["language_hints"] = language_hints

        recognition = Recognition(**recognition_args)

        logger.info(f"[{connection_id}] 实时识别实例创建成功")
        return recognition


# Service instances
qwen_chat = QwenChatService()
qwen_tts = QwenTTSService()
qwen_asr = QwenASRService()
