# Python AI Gateway 重构指导书

面向新团队的入门指南，介绍如何基于 **OpenAI Python SDK** 与 **DashScope Python SDK** 全新搭建多模态 AI 接入网关。

---

## 1. 架构概览

```
ai-gateway/
├── app/
│   ├── api/                # FastAPI 控制器 & 路由
│   ├── services/           # OpenAI / DashScope 调用封装
│   ├── pipelines/          # 请求编排、后处理
│   ├── tenants/            # 多租户配置与鉴权
│   └── core/               # 配置加载、日志、监控
├── configs/                # YAML/JSON 配置示例
├── scripts/                # 启动、工具脚本
├── tests/                  # 单元测试 & 集成测试
├── docs/                   # 设计与运维文档
├── pyproject.toml          # Poetry/ PDM 配置
├── requirements.txt        # 可选的 pip requirements
└── README.md
```

- **API 层**：FastAPI 提供 REST/gRPC 接口，可扩展 SSE / WebSocket。
- **服务层**：统一封装 SDK 调用（文本生成、语音识别、语音合成、多模态等）。
- **管道层**：实现请求预处理、后处理、内容过滤、打分等逻辑。
- **多租户**：按租户配置不同模型、限流策略、凭证。
- **观测性**：内置日志、Tracing、Prometheus 指标。
- **部署**：支持容器化（Dockerfile + Compose / K8s）。

---

## 2. 关键依赖

| 类型 | 库 | 说明 |
| --- | --- | --- |
| Web 框架 | FastAPI, Uvicorn | 高性能异步服务 |
| OpenAI | `openai` | 官方 Python SDK（>= 1.0）|
| DashScope | `dashscope` | 阿里云百炼 Python SDK |
| 音频处理 | `pydub`, `soundfile`, `webrtcvad` | 可选，用于重采样、语音增强 |
| 配置管理 | `pydantic`, `yaml`, `python-dotenv` | 配置加载、校验 |
| 认证鉴权 | `fastapi-users`, `PyJWT` | 自定义扩展 |
| 观测 | `prometheus-client`, `opentelemetry` | 指标与链路追踪 |
| 测试 | `pytest`, `pytest-asyncio`, `httptools` | 单元/集成 |

---

## 3. 环境准备

### 3.1 Python 环境
- 推荐使用 **Python 3.11+**。
- 选择 Poetry/PDM 进行依赖管理：

```bash
# 使用 Poetry
curl -sSL https://install.python-poetry.org | python3 -
poetry init
poetry add fastapi uvicorn openai dashscope pydantic[dotenv] PyYAML
poetry add --group dev pytest pytest-asyncio black isort
```

### 3.2 DashScope 依赖
- SDK 安装：`pip install dashscope`
- 需在 `.env` 中配置：
  - `DASHSCOPE_API_KEY`
  - 可选：`DASHSCOPE_BASE_URL`, `ALIYUN_REGION`, `AK_ID`, `AK_SECRET`（当需要临时 Token 时）。

### 3.3 OpenAI 依赖
- SDK 安装：`pip install openai`
- `.env` 中配置：`OPENAI_API_KEY`

### 3.4 其它工具
- 音频处理建议安装 `ffmpeg`、`sox`。
- 监控可配 Prometheus + Grafana。

---

## 4. 配置体系

### 4.1 配置结构示例（`configs/app.yaml`）

```yaml
defaultTenant: demo

providers:
  openai-default:
    type: openai
    model: gpt-4o-mini
    baseUrl: https://api.openai.com/v1
    apiKeyEnv: OPENAI_API_KEY

  dashscope-asr-default:
    type: dashscope-asr
    model: paraformer-realtime-v2
    workspaceId: your-workspace
    apiKeyEnv: DASHSCOPE_API_KEY

  dashscope-tts-default:
    type: dashscope-tts
    model: qwen-v1

pipelines:
  chat-default:
    steps:
      - type: prompt-guard
      - type: openai-completion
      - type: response-format

  asr-default:
    steps:
      - type: audio-validate
      - type: dashscope-asr
      - type: postprocess

  tts-default:
    steps:
      - type: dashscope-tts
      - type: audio-pack


limits:
  requestBodyMax: 20_MB
  perTenant:
    demo:
      rateLimit: 60/min
      quota: 10_000 tokens/day
```

> 配置加载流程：`Configs -> Pydantic Models -> Dependency Injection`。

### 4.2 环境变量

```
APP_ENV=dev
APP_PORT=8808
OPENAI_API_KEY=sk-...
DASHSCOPE_API_KEY=...
LOG_LEVEL=INFO
```

### 4.3 多租户处理
- `app/tenants/models.py`：定义租户配置（模型映射、限流规则、回调 URL 等）。
- `app/tenants/service.py`：解析请求头 / Token，加载对应租户配置。
- `app/api/dependencies.py`：FastAPI Depends 注入租户上下文。

---

## 5. 核心模块说明

### 5.1 ASR 服务（DashScope）

```python
# app/services/dashscope_asr.py
from dashscope.audio import SpeechRecognizer

class DashScopeASRService:
    def __init__(self, model: str, api_key: str, workspace: str | None = None):
        self.recognizer = SpeechRecognizer(
            model=model,
            api_key=api_key,
            workspace=workspace,
        )

    async def recognize(self, audio_bytes: bytes, sample_rate: int, format_: str = "wav"):
        response = await self.recognizer.recognize(
            audio=audio_bytes,
            format=format_,
            sample_rate=sample_rate,
            enable_punctuation=True,
            enable_itn=True,
        )
        return response.text, response.confidence
```

#### 推荐流程
1. FastAPI 接收音频（multipart 或 base64）。
2. 使用 `pydub`/`soundfile` 校验采样率、声道、位深。
3. 调用 `DashScopeASRService.recognize`。
4. 返回标准化响应（文本、置信度、耗时、原始日志 ID）。

### 5.2 文本生成（OpenAI）

```python
# app/services/openai_chat.py
from openai import AsyncOpenAI

class OpenAIChatService:
    def __init__(self, model: str, api_key: str):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def chat(self, messages: list[dict], temperature: float = 0.7):
        completion = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
        )
        choice = completion.choices[0]
        return choice.message, completion.usage
```

### 5.3 API 示例

```python
# app/api/routes/asr.py
from fastapi import APIRouter, UploadFile, Depends
from app.dependencies import get_tenant, get_services

router = APIRouter(prefix="/asr")

@router.post("/recognize")
async def recognize_asr(
    file: UploadFile,
    services = Depends(get_services),
    tenant = Depends(get_tenant),
):
    audio_bytes = await file.read()
    text, confidence = await services.asr.recognize(
        audio_bytes=audio_bytes,
        sample_rate=16_000,
        format_="wav",
    )
    return {
        "text": text,
        "confidence": confidence,
        "tenant": tenant.id,
    }
```

---

## 6. 测试与质量保证

- **单元测试**：对每个 Service/ Pipeline 编写 pytest；音频处理可使用样例 WAV。
- **集成测试**：使用 `httpx.AsyncClient` 对 FastAPI 路由做黑盒测试。
- **Mock 与回放**：
  - OpenAI/DashScope SDK 可用 `pytest-mock` 替换网络调用。
  - 真实数据可脱敏后存放在 `tests/fixtures/`。
- **代码质量**：执行 `black`, `isort`, `ruff` 等工具。

---

## 7. 部署指南

### 7.1 容器化

`Dockerfile` 示例：

```Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml poetry.lock ./
RUN pip install poetry && poetry install --no-dev
COPY app ./app
COPY configs ./configs
CMD ["poetry", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8808"]
```

### 7.2 运行

```bash
# 开发模式
poetry run uvicorn app.main:app --reload

# 生产模式（多进程）
poetry run gunicorn app.main:app \
  --worker-class uvicorn.workers.UvicornWorker \
  --workers 4 --bind 0.0.0.0:8808
```

### 7.3 配置热更新
- 可使用 Consul/Nacos/Etcd 监控配置变更，然后触发内存刷新。
- 重要配置（API Key）建议存储在密钥管理服务（AWS Secrets Manager、阿里云 KMS）。

---

## 8. 安全与合规
- **鉴权**：所有 API 接口引入 Bearer Token 或租户级 API Key。
- **访问控制**：按租户隔离模型列表、额度；支持 IP 白名单。
- **数据保护**：敏感请求可通过 HTTPS + 内部 VPC 传输。
- **审计**：记录请求 ID、模型、耗时、调用方；满足合规要求。
- **错误处理**：统一返回结构化错误（错误码、信息、追踪 ID）。

---

## 9. 运维与监控
- **日志**：结构化 JSON，包含 request_id、tenant、模型、耗时。
- **指标**：每个接口暴露 QPS、成功率、延迟、各模型调用量。
- **日志聚合**：推荐接入 ELK/ Loki 等平台。
- **报警**：基于 Prometheus/CloudWatch 设置失败率、延迟报警。

---

## 10. 迭代规划建议

1. **MVP 阶段**：实现基础聊天 + ASR + TTS；单租户。
2. **多租户扩展**：接入租户配置、认证、限流。
3. **多模态支持**：添加图片生成/识别、视频摘要。
4. **智能路由**：根据意图自动选择 Provider/ 模型。
5. **自定义插件**：开放 Pipeline Hook 给业务团队扩展。
6. **自动化运维**：完善 CI/CD、滚动更新、灰度发布。

---

## 11. 附录

- OpenAI Python SDK 文档：<https://platform.openai.com/docs/api-reference>
- DashScope Python SDK 文档：<https://dashscope.aliyun.com/api>
- FastAPI 官方文档：<https://fastapi.tiangolo.com>
- Pydantic 配置管理：<https://docs.pydantic.dev>

> 通过上述指导，新的 Python 团队可快速搭建面向文本、语音、图像等多模态的 AI 接入网关，同时确保多租户、观测性与安全性满足企业生产级要求。
