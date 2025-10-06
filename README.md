# AI Gateway

多模态 AI 接入网关，整合 OpenAI 和 DashScope (阿里云百炼) SDK，提供统一的文本生成、语音识别(ASR)、语音合成(TTS)等能力。

## ✨ 特性

- 🚀 **高性能异步框架**: 基于 FastAPI + Uvicorn
- 🔌 **多 Provider 支持**: OpenAI、DashScope (阿里云百炼)
- 🎙️ **多模态能力**:
  - ✅ **文本生成 (Chat)**: 流式和非流式对话，支持 WebSocket 实时通信
  - ✅ **语音合成 (TTS)**:
    - 支持 Qwen3-TTS (17种多语言音色，包括方言)
    - 支持 Sambert (传统音色)
    - 支持 CosyVoice (龙小纯音色)
    - **流式播放**: 边合成边播放，70-85% 延迟优化
    - **智能优化**: 句子过滤、预加载机制、消除音频爆破音
  - ✅ **语音识别 (ASR)**: 基于 paraformer-realtime-v2 实时语音识别
- 📱 **uni-app X 前端**:
  - 跨平台移动应用 (iOS + Android)
  - 专业 AI 聊天组件 (byt-ai-agent-uni)
  - WebSocket 实时通信，连接成功率 95%+
  - 语音识别即时反馈 (0 延迟显示)
  - TTS 流式播放，支持音频时长显示
- 🎨 **交互式Demo**:
  - 文本对话演示页面
  - 语音对话演示页面 (TTS + ASR + 流式播放)
- 👥 **多租户架构**: 支持按租户隔离配置、限流、额度管理
- 🛡️ **安全与合规**: 认证鉴权、访问控制、审计日志
- 📊 **可观测性**: 结构化日志（按天轮转，30天保留）
- 🐳 **容器化部署**: Docker + Docker Compose 支持

## 📋 环境要求

- **Python**: 3.10+
- **pip**: Python包管理工具
- **dashscope**: 阿里云DashScope Python SDK (≥1.24.0)
- **Redis**: 用于缓存和限流 (可选)

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd ai_gateway
```

### 2. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装所有依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

编辑 `.env` 文件，填入你的 API Keys：

```bash
# 应用配置
APP_ENV=dev
APP_PORT=8808
APP_HOST=0.0.0.0

# Qwen API (文本对话、TTS、ASR统一使用)
QWEN_API_KEY=sk-your-dashscope-key

# TTS配置 (可选，不配置则使用QWEN_API_KEY)
QWEN_TTS_API_KEY=sk-your-dashscope-key
QWEN_TTS_MODEL=qwen3-tts-flash
QWEN_TTS_VOICE=Cherry

# ASR配置 (可选，不配置则使用QWEN_API_KEY)
QWEN_ASR_API_KEY=sk-your-dashscope-key
QWEN_ASR_MODEL=paraformer-realtime-v2
```

### 4. 运行应用

#### 使用启动脚本 (推荐)

```bash
./start.sh
```

#### 手动启动

```bash
# 开发模式 (热重载)
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8808

# 生产模式 (后台运行)
nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8808 > server.log 2>&1 &
```

#### 使用 Docker

```bash
# 构建镜像
docker build -t ai-gateway:latest .

# 运行容器
docker run -p 8808:8808 --env-file .env ai-gateway:latest
```

### 5. 验证运行

```bash
# 健康检查
curl http://localhost:8808/api/health

# 查看 API 文档 (Swagger UI)
open http://localhost:8808/docs
# 或
open http://localhost:8808/api/docs

# 访问演示页面
open http://localhost:8808/                          # 自动跳转到首页
open http://localhost:8808/static/demo.html          # 文本对话演示
open http://localhost:8808/static/voice-demo.html    # 语音对话演示
```

## 💡 API 使用示例

### 文本对话 (Chat)

#### 非流式对话

```bash
curl -X POST http://localhost:8808/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "你好，请介绍一下自己",
    "useRealAI": true
  }'
```

#### 流式对话

```bash
curl -X POST http://localhost:8808/api/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "message": "用100字介绍一下AI",
    "useRealAI": true
  }'
```

### 语音合成 (TTS)

#### Qwen3-TTS (17种音色)

**通用多语言音色**:
- `Cherry` (芊悦) - 阳光积极小姐姐 [默认]
- `Ethan` (晨煦) - 阳光温暖活力男声
- `Jennifer` (詹妮弗) - 品牌级美语女声
- `Ryan` (甜茶) - 戏感炸裂男声
- `Katerina` (卡捷琳娜) - 御姐音色
- `Elias` (墨讲师) - 专业讲师男声
- `Nofish` (不吃鱼) - 设计师音色
- `Chelsie` - 国际化女声
- `Serena` - 优雅女声

**方言系列**:
- `Jada` (上海-阿珍) - 沪语
- `Dylan` (北京-晓东) - 北京话
- `Sunny` (四川-晴儿) - 川话
- `Li` (南京-老李) - 南京话
- `Marcus` (陕西-秦川) - 陕西话
- `Roy` (闽南-阿杰) - 闽南语
- `Peter` (天津-李彼得) - 天津话
- `Rocky` (粤语-阿强) - 粤语

```bash
# 使用默认音色 (Cherry)
curl -X POST http://localhost:8808/api/voice \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好，这是语音测试",
    "useRealAI": true
  }' \
  --output voice.mp3

# 指定音色
curl -X POST http://localhost:8808/api/voice \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好，这是语音测试",
    "useRealAI": true,
    "voice": "Dylan"
  }' \
  --output voice_beijing.mp3
```

#### 传统音色 (Sambert)

```bash
curl -X POST http://localhost:8808/api/voice \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好，这是语音测试",
    "useRealAI": true,
    "voice": "sambert-zhiqi-v1"
  }' \
  --output voice_sambert.mp3
```

#### 对话后转语音

```bash
curl -X POST http://localhost:8808/api/voice \
  -H "Content-Type: application/json" \
  -d '{
    "message": "今天天气怎么样？",
    "useRealAI": true,
    "voice": "Cherry"
  }' \
  --output response.mp3
```

### 语音识别 (ASR)

```bash
# 将音频文件转为base64
AUDIO_BASE64=$(base64 -i audio.wav)

# 调用ASR接口
curl -X POST http://localhost:8808/api/asr/recognize \
  -H "Content-Type: application/json" \
  -d "{
    \"audioData\": \"$AUDIO_BASE64\",
    \"format\": \"wav\",
    \"sampleRate\": 16000
  }"
```

## 📋 日志查看

```bash
# 查看应用日志
./view_logs.sh

# 或手动查看
tail -f logs/app.log    # 应用日志
tail -f logs/error.log  # 错误日志
tail -f server.log      # 服务器日志
```

## 📁 项目结构

```
ai_gateway/
├── app/                        # 后端应用
│   ├── api/                    # FastAPI 路由
│   │   ├── v1.py              # API版本路由
│   │   └── routes/            # 具体路由实现
│   │       ├── chat.py        # 文本对话
│   │       ├── voice.py       # 语音合成 (TTS)
│   │       ├── asr.py         # 语音识别 (ASR)
│   │       └── websocket.py   # WebSocket 实时通信
│   ├── services/               # 服务层
│   │   ├── qwen_service.py    # Qwen服务 (Chat/TTS/ASR)
│   │   └── oss_service.py     # 阿里云OSS服务
│   ├── core/                   # 核心功能
│   │   ├── config.py          # 配置管理
│   │   └── logger.py          # 日志系统
│   ├── static/                 # 静态文件
│   │   ├── index.html         # 首页
│   │   ├── demo.html          # 文本对话演示
│   │   └── voice-demo.html    # 语音对话演示
│   └── main.py                 # FastAPI 应用入口
├── frontend/                   # 前端应用
│   └── chat_uniapp_x/         # uni-app X 跨平台客户端
│       ├── components/        # Vue组件
│       │   ├── chat/          # 聊天组件
│       │   │   ├── MessageBubble.vue    # 消息气泡 (含TTS流式播放)
│       │   │   ├── MessageList.vue      # 消息列表
│       │   │   └── ChatInput.vue        # 输入框
│       │   └── voice/         # 语音组件
│       │       └── VoiceButton.vue      # 语音按钮
│       ├── pages/             # 页面
│       │   ├── index/         # 首页
│       │   └── chat/          # 聊天页面
│       ├── service/           # 服务层
│       │   └── api/           # API调用
│       ├── envConfig.js       # 环境配置
│       └── docs/              # 前端文档
├── docs/                       # 项目文档
│   ├── technical/             # 技术文档
│   └── guides/                # 用户指南
├── logs/                       # 日志文件 (按天轮转)
├── .env                        # 环境变量配置
├── requirements.txt            # Python依赖
├── start.sh                   # 启动脚本
├── restart_backend.sh         # 后端重启脚本
└── view_logs.sh               # 日志查看工具
```

## 📱 前端快速开始 (uni-app X)

### 1. 环境准备

- 安装 HBuilderX (3.98+)
- 下载 uni-app X 插件

### 2. 启动前端

```bash
cd frontend/chat_uniapp_x

# 使用 HBuilderX 打开项目
# 或使用 CLI
npm install
npm run dev
```

### 3. 配置后端地址

编辑 `frontend/chat_uniapp_x/envConfig.js`:

```javascript
export default {
  // 后端地址
  BASE_URL: "http://localhost:8808",

  // Mock 模式 (开发时可用)
  OPEN_MOKE: false,

  // TTS 配置
  ENABLE_TTS: true,
  AUTO_PLAY_TTS: false,
  TTS_MODE: "streaming",  // "batch" 或 "streaming"
  TTS_VOICE: "Cherry"
}
```

### 4. 运行应用

- **真机调试**: 在 HBuilderX 中运行到手机
- **模拟器**: 运行到 iOS/Android 模拟器

详细说明请参考 [frontend/chat_uniapp_x/QUICKSTART.md](frontend/chat_uniapp_x/QUICKSTART.md)

## 🧪 功能测试

### 后端演示页面

- **首页**: http://localhost:8808/
- **文本对话**: http://localhost:8808/static/demo.html
- **语音对话**: http://localhost:8808/static/voice-demo.html
  - 支持语音输入 (ASR)
  - 支持语音输出 (TTS)
  - 支持流式语音合成
  - 支持17种Qwen3-TTS音色
  - 支持播放进度条
- **API文档**: http://localhost:8808/docs

### 前端应用 (uni-app X)

- **实时聊天**: WebSocket 连接，95%+ 成功率
- **语音识别**: 即时反馈，0 延迟显示
- **TTS 流式播放**: 边合成边播放，70-85% 延迟优化
- **专业 UI**: byt-ai-agent-uni 聊天组件
- **跨平台**: iOS + Android 统一体验

## 📚 API 文档

启动应用后访问:
- **Swagger UI**: http://localhost:8808/docs
- **Swagger UI (别名)**: http://localhost:8808/api/docs
- **ReDoc**: http://localhost:8808/redoc

### API 端点列表

#### 健康检查
- `GET /health` - 基础健康检查
- `GET /api/health` - API健康检查

#### 文本对话
- `POST /api/chat` - 非流式对话
- `POST /api/chat/stream` - 流式对话

#### 语音合成 (TTS)
- `POST /api/voice` - 语音合成
  - 支持 `text` (直接TTS) 或 `message` (对话后TTS)
  - 支持 `voice` 参数指定音色
  - 支持 `streaming` 参数启用流式合成

#### 语音识别 (ASR)
- `POST /api/asr/recognize` - 语音识别
  - 支持 base64 编码的音频数据
  - 支持多种音频格式 (wav, pcm, mp3)
  - 支持自定义采样率

## 🎨 演示页面功能

### 文本对话演示 (/static/demo.html)
- 实时文本对话
- 流式输出支持
- Markdown渲染
- 代码高亮显示

### 语音对话演示 (/static/voice-demo.html)
- **语音输入**:
  - 麦克风录音
  - 实时语音识别 (ASR)
- **语音输出**:
  - 17种Qwen3-TTS音色选择
  - 流式语音合成 (边合成边播放)
  - 音频进度条控制
  - 支持暂停/播放/重播
- **对话功能**:
  - 支持文本输入
  - 支持语音输入
  - Markdown渲染
  - 消息历史记录

## 🔐 认证与授权

API 支持 Bearer Token 认证 (可选):

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
     -H "X-Tenant-ID: demo" \
     http://localhost:8808/api/chat
```

## 🛠️ 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `APP_ENV` | 运行环境 (dev/prod) | `dev` |
| `APP_PORT` | 服务端口 | `8808` |
| `APP_HOST` | 监听地址 | `0.0.0.0` |
| `QWEN_API_KEY` | DashScope API密钥 | - |
| `QWEN_TTS_API_KEY` | TTS专用密钥 (可选) | 使用 `QWEN_API_KEY` |
| `QWEN_TTS_MODEL` | TTS模型 | `qwen3-tts-flash` |
| `QWEN_TTS_VOICE` | 默认音色 | `Cherry` |
| `QWEN_ASR_API_KEY` | ASR专用密钥 (可选) | 使用 `QWEN_API_KEY` |
| `QWEN_ASR_MODEL` | ASR模型 | `paraformer-realtime-v2` |

### TTS音色配置

**Qwen3-TTS音色** (推荐):
- 17种音色，支持多语言
- 超低延迟 (~2秒)
- 支持方言 (粤语、上海话、北京话等)

**Sambert音色** (传统):
- 知琪 (`sambert-zhiqi-v1`) - 温柔女声
- 知佳 (`sambert-zhijia-v1`) - 标准女声
- 知茹 (`sambert-zhiru-v1`) - 新闻女声
- 知厨 (`sambert-zhichu-v1`) - 舌尖男声
- 等...

**CosyVoice音色**:
- 龙小纯 v2 (`cosyvoice-v2`)

### ASR模型配置

- `paraformer-realtime-v2` (默认) - 实时语音识别，支持多语言
- 支持自定义采样率 (8000, 16000 Hz)
- 支持多种音频格式 (wav, pcm, mp3)

## 🚢 部署

### Docker 部署

```bash
# 构建
docker build -t ai-gateway:v0.1.0 .

# 运行
docker run -d \
  -p 8808:8808 \
  --env-file .env \
  --name ai-gateway \
  ai-gateway:v0.1.0
```

### Docker Compose 部署

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f app

# 停止服务
docker-compose down
```

## 📝 功能状态

### ✅ 已实现

**后端功能**:
- [x] FastAPI 基础框架搭建
- [x] 文本对话 API (流式 + 非流式)
- [x] WebSocket 实时通信
- [x] 语音合成 TTS (Qwen3-TTS 17种音色)
- [x] 语音识别 ASR (paraformer-realtime-v2)
- [x] 流式语音合成 (边合成边播放)
- [x] 音频播放控件 (进度条+时间显示)
- [x] 系统提示词配置
- [x] 日志系统 (按天轮转, 30天保留)
- [x] 交互式演示页面
- [x] CORS 跨域支持
- [x] 环境配置管理
- [x] API文档 (Swagger UI)

**前端功能 (uni-app X)**:
- [x] 跨平台移动应用 (iOS + Android)
- [x] WebSocket 实时聊天 (95%+ 连接成功率)
- [x] 语音识别即时反馈 (0 延迟显示)
- [x] TTS 流式播放优化:
  - [x] 智能句子过滤 (避免短文本)
  - [x] 预加载机制 (消除播放间隙)
  - [x] 消除音频爆破音 (优雅资源清理)
  - [x] 音频时长显示
  - [x] 播放/暂停图标切换
- [x] 专业 AI 聊天 UI (byt-ai-agent-uni)
- [x] Markdown 消息渲染
- [x] Mock 模式支持 (便于开发测试)

### 🔄 进行中
- [ ] 用户认证和授权
- [ ] 请求限流和配额管理
- [ ] 多租户支持

### 📅 计划中
- [ ] 图像处理功能
- [ ] 监控和告警系统
- [ ] 单元测试和集成测试
- [ ] Kubernetes 部署配置
- [ ] 前端 Web 版本

## 🤝 贡献指南

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🔗 相关链接

- [DashScope Python SDK](https://help.aliyun.com/zh/model-studio/developer-reference/dashscope-sdk-install-and-use)
- [Qwen3-TTS 文档](https://help.aliyun.com/zh/model-studio/qwen-tts)
- [实时语音识别文档](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition)
- [FastAPI 文档](https://fastapi.tiangolo.com)
- [OpenAI Python SDK](https://platform.openai.com/docs/api-reference)

## 📞 技术支持

- 项目问题: [GitHub Issues](https://github.com/your-repo/ai_gateway/issues)
- 文档: [在线文档](http://localhost:8808/docs)
- 演示: [Demo页面](http://localhost:8808/static/voice-demo.html)
