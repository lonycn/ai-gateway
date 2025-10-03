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
        self.endpoint = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

    async def chat(self, message: str, stream: bool = False) -> dict | AsyncGenerator:
        """Send chat message to Qwen"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": "qwen-turbo",
            "input": {"messages": [{"role": "user", "content": message}]},
            "parameters": {"result_format": "message", "incremental_output": stream},
        }

        if stream:
            return self._chat_stream(headers, payload)
        else:
            return await self._chat_regular(headers, payload)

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
                                        content = data["output"]["choices"][0]["message"][
                                            "content"
                                        ]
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
        "Cherry", "Ethan", "Nofish", "Jennifer", "Ryan", "Katerina", "Elias",
        "Jada", "Dylan", "Sunny", "Li", "Marcus", "Roy", "Peter", "Rocky",
        "Chelsie", "Serena"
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

        logger.info(f"TTS Service initialized - Default Model: {self.default_model}, Voice: {self.default_voice}")

    async def synthesize(
        self, text: str, voice: Optional[str] = None, format: str = "mp3"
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
                        stream=False
                    )

                    # Get audio URL from response
                    if hasattr(response, 'output') and hasattr(response.output, 'audio'):
                        audio_url = response.output.audio.url
                        # Download audio from URL
                        audio_response = requests.get(audio_url, timeout=30)
                        audio_response.raise_for_status()
                        return audio_response.content
                    else:
                        raise ValueError("No audio URL in Qwen3-TTS response")

                audio_data = await loop.run_in_executor(None, _call_qwen3_tts)

            # Check if it's CosyVoice model
            elif voice_to_use.startswith("cosyvoice"):
                voice_name = self.COSYVOICE_VOICES.get(voice_to_use)
                if not voice_name:
                    raise ValueError(f"Unsupported CosyVoice model: {voice_to_use}")

                logger.info(f"Using CosyVoice API - Model: {voice_to_use}, Voice: {voice_name}")

                def _call_cosyvoice():
                    synthesizer = CosyVoiceSynthesizer(
                        model=voice_to_use,
                        voice=voice_name
                    )
                    return synthesizer.call(text)

                audio_data = await loop.run_in_executor(None, _call_cosyvoice)

            # Otherwise, assume it's Sambert model
            else:
                logger.info(f"Using Sambert API - Model: {voice_to_use}")

                def _call_sambert():
                    result = SambertSynthesizer.call(
                        model=voice_to_use,
                        text=text,
                        format=format
                    )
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


class QwenASRService:
    """Qwen ASR (Automatic Speech Recognition) Service - using DashScope SDK"""

    def __init__(self):
        # Set API key for dashscope SDK
        dashscope.api_key = settings.effective_asr_api_key

        # Default model: paraformer-realtime-v2
        self.default_model = "paraformer-realtime-v2"

        logger.info(f"ASR Service initialized - Default Model: {self.default_model}")

    async def recognize(
        self,
        audio_data: str,
        format: str = "wav",
        sample_rate: int = 16000,
        model: Optional[str] = None,
        language_hints: Optional[list] = None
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

        logger.info(f"ASR SDK Request - Model: {model_to_use}, Format: {format}, Rate: {sample_rate}")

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
                        'model': model_to_use,
                        'format': format,
                        'sample_rate': sample_rate,
                        'callback': None  # Synchronous mode
                    }

                    # Add language_hints only for paraformer-realtime-v2
                    if model_to_use == "paraformer-realtime-v2" and language_hints:
                        recognition_args['language_hints'] = language_hints

                    recognition = Recognition(**recognition_args)

                    # Call with audio file
                    result = recognition.call(temp_path)

                    return result

                result = await loop.run_in_executor(None, _call_recognition)

                # Check result
                if result.status_code == 200:
                    sentence = result.get_sentence()

                    # Extract text from sentence
                    text = ""
                    if isinstance(sentence, dict):
                        text = sentence.get('text', '')
                    elif isinstance(sentence, list) and len(sentence) > 0:
                        # Combine all sentence segments
                        text = ' '.join([s.get('text', '') for s in sentence if 'text' in s])
                    elif sentence is not None:
                        text = str(sentence)
                    # If sentence is None or empty, text remains ""

                    logger.info(f"ASR SDK Success - Text: {text[:100]}...")

                    return {
                        "success": True,
                        "text": text,
                        "confidence": 0.95  # SDK doesn't provide confidence for file-based recognition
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


# Service instances
qwen_chat = QwenChatService()
qwen_tts = QwenTTSService()
qwen_asr = QwenASRService()
