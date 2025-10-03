"""
Pytest configuration and shared fixtures
"""
import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient

from app.main import app


@pytest.fixture
def client():
    """Synchronous test client"""
    return TestClient(app)


@pytest.fixture
async def async_client():
    """Asynchronous test client"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def mock_openai_key():
    """Mock OpenAI API key"""
    return "sk-test-key-1234567890"


@pytest.fixture
def mock_dashscope_key():
    """Mock DashScope API key"""
    return "test-dashscope-key-1234567890"


@pytest.fixture
def sample_chat_messages():
    """Sample chat messages for testing"""
    return [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello, how are you?"},
    ]


@pytest.fixture
def sample_audio_bytes():
    """Sample audio bytes for testing (empty WAV header)"""
    # Minimal WAV file header (44 bytes)
    return b"RIFF" + b"\x00" * 40


@pytest.fixture
def mock_tenant_config():
    """Mock tenant configuration"""
    return {
        "id": "test-tenant",
        "name": "Test Tenant",
        "rate_limit": "60/min",
        "allowed_models": ["gpt-4o-mini", "paraformer-realtime-v2"],
        "quotas": {
            "tokens": 100000,
            "requests": 1000,
            "audio_minutes": 60,
        },
    }
