# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Gateway is a multi-modal AI access gateway built with FastAPI, integrating Alibaba Cloud's DashScope (Qwen) for text chat, text-to-speech (TTS), and automatic speech recognition (ASR) capabilities. The project includes both a Python backend API and a uni-app x frontend for cross-platform AI conversation interfaces.

## Development Commands

### Environment Setup
```bash
# Install dependencies (choose one)
pip install -r requirements.txt           # Direct pip
make install-dev                          # Using Make + Poetry
poetry install                            # Using Poetry

# Create .env from template
cp .env.example .env
# Then edit .env to add your QWEN_API_KEY from https://dashscope.console.aliyun.com/apiKey
```

### Running the Application
```bash
# Development mode with auto-reload (recommended)
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8808
make dev                                  # Alternative using Make

# Production mode
./start.sh                                # Using startup script
make run                                  # Using Make with Gunicorn

# Restart backend (when config changes)
./restart_backend.sh
```

### Testing
```bash
# Run all tests
make test
pytest -v

# Run with coverage report
make test-cov
pytest --cov=app --cov-report=html --cov-report=term-missing

# Run specific test types
pytest -m unit                            # Unit tests only
pytest -m integration                     # Integration tests only
pytest -m "not slow"                      # Skip slow tests

# Run single test file
pytest tests/test_main.py -v
```

### Code Quality
```bash
# Format code (auto-fix)
make format
black app/ tests/
isort app/ tests/

# Check code quality (no changes)
make lint
ruff check app/ tests/
mypy app/

# Check formatting without changes
make format-check

# Run all quality checks
make quality                              # format + lint + test
```

### Logs
```bash
# View application logs
./view_logs.sh
tail -f logs/app.log                      # Application logs
tail -f logs/error.log                    # Error logs only
tail -f server.log                        # Server output
```

### Docker
```bash
# Build image
docker build -t ai-gateway:latest .
make docker-build

# Run container
docker run -p 8808:8808 --env-file .env ai-gateway:latest

# Docker Compose
make docker-up                            # Start services
make docker-down                          # Stop services
make docker-logs                          # View logs
```

## Architecture Overview

### Core System Structure

**Multi-Service Provider Architecture**: The gateway is designed to integrate multiple AI service providers (currently DashScope/Qwen, with OpenAI support planned), with a unified API interface for clients.

**Service Layer Pattern**: Business logic is isolated in `app/services/`:
- `qwen_service.py` - Qwen chat, TTS, and ASR integration with DashScope SDK
- `oss_service.py` - Alibaba Cloud OSS for file storage

**API Route Organization** (`app/api/routes/`):
- `chat.py` - Text conversation endpoints (streaming and non-streaming)
- `voice.py` - TTS synthesis with 17 voice options (Qwen3-TTS, Sambert, CosyVoice)
- `asr.py` - Speech recognition endpoints
- `websocket.py` - Real-time WebSocket chat for low-latency streaming

**Configuration Management** (`app/core/`):
- `config.py` - Pydantic Settings with environment variable loading and validation
- `logger.py` - Structured logging with daily rotation (30-day retention)

### Key Architectural Patterns

**Streaming Response Handling**: The codebase uses two distinct streaming patterns:
1. **HTTP SSE Streaming** (`_chat_stream` in qwen_service.py) - For REST API endpoints with `data:` prefixed Server-Sent Events
2. **WebSocket Streaming** (`stream_chat` in qwen_service.py) - AsyncGenerator pattern for real-time bidirectional communication

**API Key Management**: Supports both unified and service-specific API keys:
- `QWEN_API_KEY` - Primary key used as fallback
- `QWEN_TTS_API_KEY` - Optional TTS-specific key
- `QWEN_ASR_API_KEY` - Optional ASR-specific key
- Properties `effective_tts_api_key` and `effective_asr_api_key` in Settings handle fallback logic

**CORS Configuration**: Dynamic CORS origin parsing from comma-separated `CORS_ORIGINS` environment variable, supporting multiple frontend URLs for development and production.

### Frontend Integration

**uni-app x Client** (`frontend/chat_uniapp_x/`):
- Built with Vue 3 and TypeScript (UTS)
- Uses **byt-ai-agent-uni** plugin for professional AI chat UI components
- Supports mock mode (`OPEN_MOKE=true`) for UI testing without backend
- WebSocket integration path: `ws://localhost:8808/api/ws/chat`

**Static Demo Pages** (`app/static/`):
- `index.html` - Landing page
- `demo.html` - Text chat demonstration with Markdown rendering
- `voice-demo.html` - Voice chat with ASR/TTS and audio playback controls

### TTS Voice System

**Three Voice Engine Types**:
1. **Qwen3-TTS** (Recommended, default) - 17 voices including multilingual and dialect options (Cherry, Ethan, Jennifer, Dylan, etc.)
2. **Sambert** - Traditional voices (zhiqi-v1, zhijia-v1, zhiru-v1, zhichu-v1)
3. **CosyVoice** - Specialized voices (longxiaochun v2)

Voice selection is handled in `qwen_service.py` with automatic engine detection based on voice name prefix.

### WebSocket Real-time Chat

**Connection Flow** (see WEBSOCKET_SETUP.md for details):
1. Client connects to `ws://localhost:8808/api/ws/chat`
2. Server sends `connected` message with connectionId and agentId
3. Client sends `{"type": "message", "content": "..."}`
4. Server streams response with `ai_response` messages (incremental content)
5. Server sends final message with `done: true`

**Message Types**:
- `connected` - Connection established
- `message` - Client sends message
- `ai_response_start` - Response begins
- `ai_response` - Incremental response chunks
- `ping`/`pong` - Heartbeat mechanism
- `error` - Error notifications

## Code Style and Conventions

**Python Style**:
- Black formatter (line length: 100)
- isort for import sorting (profile: black)
- Type hints encouraged but not enforced (`disallow_untyped_defs = false` in mypy config)
- Async/await pattern for all I/O operations

**Testing Markers** (use with `pytest -m <marker>`):
- `unit` - Fast unit tests
- `integration` - Integration tests requiring external services
- `slow` - Tests that take significant time
- `asyncio` - Async test functions
- `audio` - Tests requiring audio processing
- `openai` / `dashscope` - Tests requiring specific API credentials

**Logging Standards**:
- Use structured logging via `app.core.logger`
- Logs rotate daily and retain for 30 days
- Log startup configuration (environment, port, CORS origins)
- Log all API errors with context

## Environment Variables

**Required**:
- `QWEN_API_KEY` - DashScope API key (get from https://dashscope.console.aliyun.com/apiKey)

**Application**:
- `APP_ENV` - Environment (dev/prod, default: dev)
- `APP_PORT` - Server port (default: 8808)
- `APP_HOST` - Bind address (default: 0.0.0.0)
- `LOG_LEVEL` - Logging level (default: INFO)

**CORS**:
- `CORS_ORIGINS` - Comma-separated allowed origins (default includes localhost:3000, 8080, 8000, 8808, 5173)
- `CORS_ALLOW_CREDENTIALS` - Allow credentials (default: true)

**Service-Specific** (optional, falls back to QWEN_API_KEY):
- `QWEN_TTS_API_KEY` - TTS service key
- `QWEN_TTS_MODEL` - TTS model (default: qwen3-tts-flash)
- `QWEN_TTS_VOICE` - Default voice (default: Cherry)
- `QWEN_ASR_API_KEY` - ASR service key
- `QWEN_ASR_MODEL` - ASR model (default: paraformer-realtime-v2)

**Alibaba Cloud OSS** (optional):
- `ALIYUN_OSS_ACCESSKEYID` / `ALIYUN_OSS_ACCESSKEYSECRET` - OSS credentials
- `ALIYUN_OSS_BUCKET` - OSS bucket name
- `ALIYUN_OSS_ENDPOINT` - OSS endpoint
- `ALIYUN_OSS_REGION` - Region (default: cn-shanghai)

## API Endpoints Reference

**Health**:
- `GET /health` - Basic health check
- `GET /api/health` - Detailed health with version info

**Chat**:
- `POST /api/chat` - Non-streaming chat
- `POST /api/chat/stream` - Streaming chat with SSE

**Voice (TTS)**:
- `POST /api/voice` - Text-to-speech synthesis
  - Accepts `text` (direct TTS) or `message` (chat then TTS)
  - Optional `voice` parameter for voice selection
  - Optional `streaming` parameter for chunked audio

**ASR**:
- `POST /api/asr/recognize` - Speech recognition
  - Requires base64-encoded audio in `audioData`
  - Supports wav, pcm, mp3 formats
  - Configurable `sampleRate` (8000 or 16000 Hz)

**WebSocket**:
- `WS /api/ws/chat` - Real-time chat with streaming responses

**Documentation**:
- `GET /docs` - Swagger UI
- `GET /api/docs` - Redirects to /docs
- `GET /redoc` - ReDoc documentation

## Important Notes

**Model Configuration**: The chat endpoint in qwen_service.py line 39 currently uses `qwen3-tts-flash` model for chat, which appears to be a TTS model name. This should likely be `qwen-turbo` or another chat model. The `stream_chat` method correctly uses `qwen-turbo`.

**Testing Coverage**: The project has test infrastructure (`pytest.ini`, `conftest.py`) but limited test files. When adding features, create corresponding tests in `tests/` directory.

**Frontend-Backend Coordination**: When switching between Mock and Real modes in the frontend, both frontend and backend services need to be restarted for configuration changes to take effect. See WEBSOCKET_SETUP.md for detailed troubleshooting.

**Audio Processing Dependencies**: `pydub` and `soundfile` are commented out in requirements.txt but may be needed for advanced audio processing. They're marked as optional extras in pyproject.toml.

**Multi-tenant Architecture**: The codebase has placeholder directories (`app/tenants/`, `app/pipelines/`) suggesting planned multi-tenant support with per-tenant rate limiting and quota management, but this is not yet implemented.
