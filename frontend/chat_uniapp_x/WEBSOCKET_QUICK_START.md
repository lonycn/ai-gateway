# WebSocket 快速开始指南

## 🎯 当前状态

✅ **Mock 模式已启用** - 可以立即测试 UI 功能（使用模拟数据）
⚠️ **WebSocket 真实连接未启用** - 需要以下步骤才能使用真实 AI 对话

## 🚀 两种使用方式

### 方式 1: Mock 模式（当前配置）

**特点**：
- ✅ 无需后端 API，立即可用
- ✅ 模拟完整对话流程
- ❌ 不是真实 AI 响应

**使用方法**：
1. 当前配置已启用 Mock 模式
2. 刷新浏览器即可使用
3. 对话内容为预设的模拟数据

---

### 方式 2: 真实 WebSocket 对话（推荐）

**特点**：
- ✅ 真实 Qwen AI 对话
- ✅ 流式逐字输出
- ✅ 支持语音合成和识别

**快速步骤**：

#### 1️⃣ 修改前端配置（1 分钟）

编辑 `frontend/chat_uniapp_x/envConfig.js`，修改两行：

```javascript
// 第 13-14 行，将 true 改为 false
OPEN_MOKE: false,  // ⚠️ 改为 false
USE_MOCK: false,   // ⚠️ 改为 false
```

#### 2️⃣ 重启后端服务（30 秒）

```bash
cd /Users/orange/pycode/ai_gateway
./restart_backend.sh
```

后端日志应该显示：
```
INFO:     Started server process
INFO:     Application startup complete.
```

#### 3️⃣ 重启前端服务（30 秒）

```bash
cd frontend/chat_uniapp_x
# 停止当前服务 (Ctrl+C)
npm run dev
```

#### 4️⃣ 验证连接（10 秒）

打开浏览器控制台（F12），进入聊天页面，应该看到：

```
✅ WebSocket连接成功
connectionId: ws_xxxxx
agentId: qwen-turbo
```

#### 5️⃣ 开始对话

发送消息，AI 将流式逐字回复！

## 🔍 故障排查

### 问题：WebSocket 连接失败

**检查后端是否运行**：
```bash
curl http://localhost:8808/health
```

应该返回：
```json
{"status":"healthy","version":"0.1.0","service":"ai-gateway"}
```

**检查配置**：
- ✅ `envConfig.js` 中 `OPEN_MOKE: false`
- ✅ `WS_CHAT_PATH: '/api/ws/chat'` (包含 /api 前缀)
- ✅ 后端服务已重启
- ✅ 前端服务已重启

### 问题：无 AI 响应

**检查 QWEN_API_KEY**：
```bash
cat .env | grep QWEN_API_KEY
```

应该看到：
```
QWEN_API_KEY=sk-xxxxxxxxx
```

如果为空，获取 API Key：
1. 访问：https://dashscope.console.aliyun.com/apiKey
2. 复制 API Key
3. 更新 `.env` 文件：`QWEN_API_KEY=sk-你的密钥`
4. 重启后端服务

## 📊 WebSocket 连接流程

```
前端                          后端
 |                             |
 |--- WebSocket 连接请求 ----->|
 |     ws://localhost:8808/api/ws/chat
 |                             |
 |<-- 连接成功 ----------------|
 |    {"type":"connected"}     |
 |                             |
 |--- 发送消息 --------------->|
 |    {"type":"message",       |
 |     "content":"你好"}        |
 |                             |
 |<-- 流式响应开始 ------------|
 |    {"type":"ai_response_start"}
 |                             |
 |<-- AI响应块 1 --------------|
 |    {"content":"你", "done":false}
 |                             |
 |<-- AI响应块 2 --------------|
 |    {"content":"好", "done":false}
 |                             |
 |<-- AI响应块 N --------------|
 |    {"content":"！", "done":false}
 |                             |
 |<-- 响应完成 ----------------|
 |    {"content":"", "done":true}
 |                             |
```

## 📚 完整文档

详细配置和高级功能请参考：
- `/Users/orange/pycode/ai_gateway/WEBSOCKET_SETUP.md`

## ✅ 测试清单

启用真实 WebSocket 前检查：

- [ ] `.env` 中 `QWEN_API_KEY` 已配置
- [ ] `envConfig.js` 中 `OPEN_MOKE: false`
- [ ] 后端服务已重启
- [ ] 前端服务已重启
- [ ] 浏览器控制台显示 "WebSocket连接成功"
- [ ] 发送消息能收到 AI 回复

---

**准备好了吗？开始真实 AI 对话体验！** 🚀
