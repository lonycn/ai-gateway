"""
Configuration management for AI Gateway
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_ENV: str = "dev"
    APP_PORT: int = 8000
    APP_HOST: str = "0.0.0.0"
    LOG_LEVEL: str = "INFO"

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8080,http://localhost:8000"
    CORS_ALLOW_CREDENTIALS: bool = True

    # Qwen API
    QWEN_API_KEY: str

    # Qwen Chat
    QWEN_CHAT_MODEL: str = "qwen-turbo"
    QWEN_SYSTEM_PROMPT: Optional[str] = None

    # Qwen TTS
    QWEN_TTS_API_KEY: Optional[str] = None
    QWEN_TTS_ENDPOINT: str = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    QWEN_TTS_MODEL: str = "cosyvoice-v1"
    QWEN_TTS_VOICE: str = "longxiaochun"
    QWEN_TTS_SPEED: float = 1.0
    QWEN_TTS_VOLUME: int = 50
    QWEN_TTS_SAMPLE_RATE: int = 22050
    QWEN_TTS_FORMAT: str = "mp3"

    # Qwen ASR
    QWEN_ASR_API_KEY: Optional[str] = None
    QWEN_ASR_ENDPOINT: str = "https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription"
    QWEN_ASR_MODEL: str = "paraformer-v2"

    # 阿里云 OSS
    ALIYUN_OSS_ACCESSKEYID: Optional[str] = None
    ALIYUN_OSS_ACCESSKEYSECRET: Optional[str] = None
    ALIYUN_OSS_BUCKET: Optional[str] = None
    ALIYUN_OSS_FOLDER: str = ""
    ALIYUN_OSS_ENDPOINT: Optional[str] = None
    ALIYUN_OSS_REGION: str = "cn-shanghai"
    ALIYUN_OSS_CDNDOMAIN: Optional[str] = None
    ALIYUN_OSS_URL: Optional[str] = None
    ALIYUN_OSS_DOMAIN: Optional[str] = None
    ALIYUN_OSS_SSL: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def cors_origins_list(self) -> list[str]:
        """Get CORS origins as list"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    @property
    def effective_tts_api_key(self) -> str:
        """Get effective TTS API key (fallback to main key)"""
        return self.QWEN_TTS_API_KEY or self.QWEN_API_KEY

    @property
    def effective_asr_api_key(self) -> str:
        """Get effective ASR API key (fallback to main key)"""
        return self.QWEN_ASR_API_KEY or self.QWEN_API_KEY


# Global settings instance
settings = Settings()
