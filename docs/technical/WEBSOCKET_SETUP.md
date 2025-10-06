# WebSocket 实时对话配置说明

## 🎯 概述

AI Gateway 现已支持 WebSocket 实时对话功能，可与 byt-ai-agent-uni 插件完美集成。

## ✅ 已完成的配置

### 1. **后端 WebSocket 支持**

新增文件：`app/api/v1/websocket.py`
- WebSocket 端点：`ws://localhost:8808/api/ws/chat`
- 支持流式AI对话
- 心跳检测机制
- 连接管理器

### 2. **路由注册**

`app/api/v1.py` 已注册 WebSocket 路由：
```python
router.include_router(websocket.router, tags=["websocket"])
```

### 3. **QwenChatService 流式方法**

`app/services/qwen_service.py` 新增 `stream_chat` 方法：
- 专门为 WebSocket 优化
- 异步生成器模式
- 逐字符流式输出

## 🚀 使用方法

### 方案 A: Mock 模式（快速测试 UI）

**适用场景**：
- 测试前端 UI 功能
- 演示对话界面
- 无需真实 AI 响应

**配置步骤**：
1. `envConfig.js` 保持当前配置：
```javascript
OPEN_MOKE: true,  // 启用 Mock 模式
USE_MOCK: true,
```

2. 刷新前端页面即可使用

**优点**：
- ✅ 无需后端 API
- ✅ 立即可用
- ✅ 稳定的模拟数据

**缺点**：
- ❌ 不是真实 AI 对话
- ❌ 无法测试后端集成

### 方案 B: 真实 WebSocket 连接（推荐）

**适用场景**：
- 真实 AI 对话
- 完整功能测试
- 生产环境部署

**配置步骤**：

#### 1. 修改前端配置

编辑 `frontend/chat_uniapp_x/envConfig.js`：

```javascript
export const envConfig = {
  NODE_ENV: 'development',
  API_BASE_URL: 'http://localhost:8808',

  // 关闭 Mock 模式，使用真实 API
  OPEN_MOKE: false,  // ⚠️ 改为 false
  USE_MOCK: false,   // ⚠️ 改为 false
  MOCK_URL: '',

  // WebSocket 配置
  WEBSOCKET_URL: 'ws://localhost:8808',
  WS_CHAT_PATH: '/api/ws/chat',  // ⚠️ 注意路径包含 /api 前缀

  TOKEN_KEY: 'ai_gateway_token',
  REQUEST_TIMEOUT: 60000,
};
```

#### 2. 重启后端服务

后端需要加载新的 WebSocket 路由：

```bash
cd /Users/orange/pycode/ai_gateway

# 方法 1: 使用重启脚本
./restart_backend.sh

# 方法 2: 手动重启
pkill -f "uvicorn app.main:app"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8808
```

#### 3. 重启前端服务

让配置生效：

```bash
cd frontend/chat_uniapp_x

# 停止当前服务 (Ctrl+C)
# 然后重新启动
npm run dev
```

#### 4. 验证连接

打开浏览器控制台（F12），应该看到：

```
✅ WebSocket连接成功
connectionId: ws_1759550594525_default
agentId: qwen-turbo
```

## 📊 WebSocket 消息格式

### 客户端 → 服务端

#### 1. 发送消息
```json
{
  "type": "message",
  "content": "你好，请介绍一下自己"
}
```

#### 2. 心跳（可选）
```json
{
  "type": "ping"
}
```

### 服务端 → 客户端

#### 1. 连接成功
```json
{
  "type": "connected",
  "connectionId": "ws_1759550594525_default",
  "agentId": "qwen-turbo",
  "message": "WebSocket连接成功"
}
```

#### 2. AI 响应开始
```json
{
  "type": "ai_response_start",
  "timestamp": 1759550594525
}
```

#### 3. 流式 AI 响应（多次）
```json
{
  "type": "ai_response",
  "content": "你",           // 当前字符块
  "fullContent": "你好！我",  // 累计内容
  "done": false
}
```

#### 4. AI 响应完成
```json
{
  "type": "ai_response",
  "content": "",
  "fullContent": "你好！我是AI Gateway智能助手...",
  "done": true,
  "timestamp": 1759550596789
}
```

#### 5. 心跳响应
```json
{
  "type": "pong",
  "timestamp": 1759550594525
}
```

#### 6. 错误消息
```json
{
  "type": "error",
  "error": "错误描述"
}
```

## 🔧 故障排查

### 问题 1: WebSocket 连接失败

**症状**：
```
WebSocket连接发生错误
error: '未知错误'
```

**解决方案**：
1. **检查后端服务是否运行**：
   ```bash
   curl http://localhost:8808/health
   # 应该返回: {"status":"healthy","version":"0.1.0","service":"ai-gateway"}
   ```

2. **检查 WebSocket 路径**：
   - 确保 `WS_CHAT_PATH: '/api/ws/chat'` （包含 /api 前缀）
   - WebSocket 完整地址：`ws://localhost:8808/api/ws/chat`

3. **检查后端日志**：
   ```bash
   tail -f logs/backend.log
   # 应该看到: "WebSocket connected: ws_xxxxx"
   ```

4. **重启后端服务**：
   ```bash
   ./restart_backend.sh
   ```

### 问题 2: 后端连接正常，但无 AI 响应

**原因**：QWEN_API_KEY 未配置或无效

**解决方案**：
1. 检查 `.env` 文件：
   ```bash
   cat .env | grep QWEN_API_KEY
   ```

2. 确保 API Key 有效：
   - 获取地址：https://dashscope.console.aliyun.com/apiKey
   - 格式：`QWEN_API_KEY=sk-xxxxxxxxx`

3. 重启后端让配置生效

### 问题 3: Mock 模式无法关闭

**症状**：明明设置了 `OPEN_MOKE: false`，但仍然是 Mock 数据

**解决方案**：
1. **清除浏览器缓存**：Ctrl+Shift+R (Windows) / Cmd+Shift+R (Mac)

2. **重启前端服务**：
   ```bash
   # 停止服务 (Ctrl+C)
   npm run dev
   ```

3. **检查配置**：
   ```javascript
   // 在浏览器控制台运行
   import { envConfig } from './envConfig.js';
   console.log('OPEN_MOKE:', envConfig.OPEN_MOKE);
   ```

### 问题 4: CORS 错误

**症状**：
```
Access to XMLHttpRequest/WebSocket has been blocked by CORS policy
```

**解决方案**：
后端 `.env` 文件确保包含端口 5173：
```bash
CORS_ORIGINS=http://localhost:3000,http://localhost:8080,http://localhost:8808,http://localhost:5173
```

## 📈 性能优化建议

### 1. WebSocket 连接池

生产环境建议实现连接池管理：
- 限制单个客户端最大连接数
- 实现连接超时自动清理
- 监控活跃连接数

### 2. 消息队列

对于高并发场景：
- 实现消息队列缓冲
- 限流保护
- 优先级调度

### 3. 资源限制

设置合理的资源限制：
- 单个消息最大长度
- 响应超时时间
- 最大并发连接数

## 🔐 安全建议

### 1. 认证

生产环境必须实现认证：
```javascript
// 前端携带 token
ws://localhost:8808/api/ws/chat?token=user_token_here

// 后端验证
async def websocket_chat_endpoint(
    websocket: WebSocket,
    token: str = Query(...),  // 必需参数
```

### 2. 速率限制

防止滥用：
- 单个用户消息频率限制
- IP 级别速率限制
- 连接频率限制

### 3. 输入验证

严格验证用户输入：
- 消息长度限制
- 内容过滤
- 格式验证

## 📚 相关文档

- FastAPI WebSocket 文档：https://fastapi.tiangolo.com/advanced/websockets/
- byt-ai-agent-uni 插件：https://ext.dcloud.net.cn/plugin?id=22507
- DashScope API：https://help.aliyun.com/zh/dashscope/

## 🎉 测试清单

部署前检查：

- [ ] 后端服务运行正常 (`/health` 返回 200)
- [ ] WebSocket 端点可访问 (`ws://localhost:8808/api/ws/chat`)
- [ ] QWEN_API_KEY 配置正确
- [ ] CORS 配置包含前端端口
- [ ] 前端 `OPEN_MOKE: false`
- [ ] 浏览器控制台无错误
- [ ] 能发送消息并收到 AI 响应
- [ ] 流式输出逐字显示
- [ ] 心跳机制正常工作

---

**配置完成后，享受实时 AI 对话体验！** 🚀
