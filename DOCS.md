# 项目文档索引

本项目的完整文档指南。

## 📚 后端文档（根目录）

### 核心文档

- **[README.md](README.md)** - 项目总览、功能特性、快速开始
- **[CLAUDE.md](CLAUDE.md)** - Claude Code 开发指南、项目架构、开发命令
- **[.env.example](.env.example)** - 环境变量配置模板（详细注释）

### 技术文档 (docs/technical/)

- **[WEBSOCKET_SETUP.md](docs/technical/WEBSOCKET_SETUP.md)** - WebSocket 实时聊天集成
  - 连接流程和消息协议
  - 前后端集成步骤
  - 故障排查指南

- **[TTS_STREAMING_SUMMARY.md](docs/technical/TTS_STREAMING_SUMMARY.md)** - TTS 流式播放技术总结
  - 架构设计和实现原理
  - 性能优化策略
  - 三大核心优化（句子过滤、预加载、消除爆破音）

### 用户指南 (docs/guides/)

- **[SYSTEM_PROMPT.md](docs/guides/SYSTEM_PROMPT.md)** - 系统提示词配置指南
  - 配置方法和最佳实践
  - 7 个实用示例（客服、技术支持、教师等）
  - 常见问题和故障排查

## 🎨 前端文档（frontend/chat_uniapp_x/）

### 核心文档

- **[README.md](frontend/chat_uniapp_x/README.md)** - uni-app X 前端总览
  - 项目结构和技术栈
  - 快速开始和开发指南
  - 组件说明

- **[QUICKSTART.md](frontend/chat_uniapp_x/QUICKSTART.md)** - 前端快速开始
  - 环境配置
  - 运行步骤
  - 常见问题

### 优化文档 (docs/)

- **[WEBSOCKET_OPTIMIZATION.md](frontend/chat_uniapp_x/docs/WEBSOCKET_OPTIMIZATION.md)** - WebSocket 连接优化
  - 问题分析（连接泄漏、并发连接）
  - 优化方案（连接锁、智能重连）
  - 性能提升（95%+ 连接成功率）

- **[VOICE_OPTIMIZATION.md](frontend/chat_uniapp_x/docs/VOICE_OPTIMIZATION.md)** - 语音识别用户体验优化
  - 即时反馈（0 延迟显示）
  - 本地音频播放
  - 识别状态可视化
  - 用户体验提升对比

### TTS 功能文档 (docs/)

- **[TTS_ENHANCEMENT.md](frontend/chat_uniapp_x/docs/TTS_ENHANCEMENT.md)** - TTS 功能增强
  - 音频时长显示
  - 播放状态图标
  - 流式/批量模式配置

- **[TTS_STREAMING.md](frontend/chat_uniapp_x/docs/TTS_STREAMING.md)** - TTS 流式播放实现
  - 前端流式架构
  - 句子分割策略
  - 播放队列管理

- **[TTS_STREAMING_OPTIMIZATION.md](frontend/chat_uniapp_x/docs/TTS_STREAMING_OPTIMIZATION.md)** - TTS 流式播放优化
  - 智能句子过滤（避免短文本）
  - 预加载机制（消除播放间隙）
  - 消除音频爆破音（优雅资源清理）

## 🗂️ 文档分类

### 入门必读
1. [README.md](README.md) - 了解项目
2. [.env.example](.env.example) - 配置环境
3. [QUICKSTART.md](frontend/chat_uniapp_x/QUICKSTART.md) - 启动项目

### 开发指南
1. [CLAUDE.md](CLAUDE.md) - 开发环境和命令
2. [WEBSOCKET_SETUP.md](docs/technical/WEBSOCKET_SETUP.md) - WebSocket 集成
3. [SYSTEM_PROMPT.md](docs/guides/SYSTEM_PROMPT.md) - AI 行为配置

### 优化参考
1. [WEBSOCKET_OPTIMIZATION.md](frontend/chat_uniapp_x/docs/WEBSOCKET_OPTIMIZATION.md) - 连接优化
2. [VOICE_OPTIMIZATION.md](frontend/chat_uniapp_x/docs/VOICE_OPTIMIZATION.md) - 语音优化
3. [TTS_STREAMING_OPTIMIZATION.md](frontend/chat_uniapp_x/docs/TTS_STREAMING_OPTIMIZATION.md) - TTS流式优化

## 📝 文档维护说明

### 已删除的临时文档
以下文档是开发过程中的临时记录，已整合到核心文档中：

**后端**：
- `test_ai_chat_message.py` - 临时测试脚本
- `test_websocket_connection.py` - 临时测试脚本

**前端**：
- `CHANGELOG.md` - 变更日志（已整合到 README）
- `CORS_SETUP.md` - CORS 配置（已整合到 WEBSOCKET_SETUP）
- `DISPLAY_FIX.md` - 显示问题修复记录
- `INTEGRATION.md` - 集成说明（已整合到 README）
- `SCROLL_FIX.md` - 滚动问题修复记录
- `STYLE_OPTIMIZATION.md` - 样式优化记录
- `TOKEN_FIX.md` - Token 问题修复记录
- `VOICE_FIX.md` - 语音问题修复记录（已整合到 VOICE_OPTIMIZATION）
- `VOICE_SOLUTION.md` - 语音解决方案（已整合到 VOICE_OPTIMIZATION）
- `WEBSOCKET_FIX.md` - WebSocket 问题修复记录
- `WEBSOCKET_QUICK_START.md` - WebSocket 快速开始（已整合）

### 文档原则
- ✅ **必要性**：只保留核心和长期有用的文档
- ✅ **简洁性**：避免内容重复，定期整合临时文档
- ✅ **可维护性**：文档结构清晰，便于查找和更新
- ✅ **实用性**：包含示例、最佳实践和故障排查

## 🎯 快速导航

### 我想...

**配置项目**
→ [.env.example](.env.example)

**启动项目**
→ [README.md](README.md) + [QUICKSTART.md](frontend/chat_uniapp_x/QUICKSTART.md)

**定制 AI 行为**
→ [SYSTEM_PROMPT.md](docs/guides/SYSTEM_PROMPT.md)

**集成 WebSocket**
→ [WEBSOCKET_SETUP.md](docs/technical/WEBSOCKET_SETUP.md)

**解决连接问题**
→ [WEBSOCKET_OPTIMIZATION.md](frontend/chat_uniapp_x/docs/WEBSOCKET_OPTIMIZATION.md)

**优化语音体验**
→ [VOICE_OPTIMIZATION.md](frontend/chat_uniapp_x/docs/VOICE_OPTIMIZATION.md)

**实现 TTS 流式播放**
→ [TTS_STREAMING_SUMMARY.md](docs/technical/TTS_STREAMING_SUMMARY.md)

**了解项目架构**
→ [CLAUDE.md](CLAUDE.md)

## 📧 反馈和贡献

如果你发现文档有误或需要改进，欢迎提交 Issue 或 Pull Request。
