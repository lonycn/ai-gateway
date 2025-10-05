# 🚀 快速启动指南

## 一、启动后端服务

```bash
# 进入项目根目录
cd /Users/orange/pycode/ai_gateway

# 激活虚拟环境（如果有）
source venv/bin/activate

# 启动后端服务
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8808

# 或使用启动脚本
./start.sh
```

**验证后端是否启动成功**:
- 浏览器访问: http://localhost:8808/docs
- 应该看到 Swagger API 文档

## 二、打开前端项目

### 方法 1: 使用 HBuilderX（推荐）

1. 打开 HBuilderX
2. 文件 -> 打开目录
3. 选择 `/Users/orange/pycode/ai_gateway/frontend/chat_uniapp_x`
4. 等待项目加载完成

### 方法 2: 命令行

```bash
cd /Users/orange/pycode/ai_gateway/frontend/chat_uniapp_x

# 如果使用 HBuilderX CLI
hx .
```

## 三、运行项目

### H5 端（最快）

1. 在 HBuilderX 中，点击顶部菜单 "运行" -> "运行到浏览器" -> "Chrome"
2. 浏览器自动打开，显示首页
3. 点击"开始对话"按钮
4. 测试文字对话功能

### 微信小程序

1. 确保已安装微信开发者工具
2. 点击 "运行" -> "运行到小程序模拟器" -> "微信开发者工具"
3. 在微信开发者工具中查看效果

### Android APP

1. 连接 Android 手机或启动模拟器
2. 点击 "运行" -> "运行到手机或模拟器" -> 选择设备
3. 等待安装完成

## 四、功能测试

### 测试文字对话

1. 进入对话页面
2. 确保"文字"模式选中（📝 文字）
3. 在输入框输入：`你好，请介绍一下你自己`
4. 点击"发送"
5. 等待 AI 回复

**预期结果**:
- 用户消息显示在右侧（蓝色气泡）
- AI 回复显示在左侧（白色气泡）
- 消息自动滚动到底部

### 测试语音对话

1. 切换到"语音"模式（🎤 语音）
2. 选择语音音色（默认 Cherry）
3. 按住"🎤 按住说话"按钮
4. 对着麦克风说话（例如：`今天天气怎么样？`）
5. 松开按钮
6. 等待语音识别和 AI 回复

**预期结果**:
- 显示录音时长
- 识别出语音内容并显示
- AI 文字回复
- 自动播放 AI 语音回复

### 测试语音选择

1. 在语音模式下，点击语音选择器
2. 选择不同的音色（如 Ethan、Jennifer）
3. 发送消息测试不同语音效果

## 五、常见问题排查

### ❌ 问题：无法连接到服务器

**检查步骤**:
```bash
# 1. 检查后端是否运行
curl http://localhost:8808/api/health

# 2. 应该返回
# {"status":"healthy","version":"0.1.0","service":"ai-gateway"}
```

**解决方案**:
- 确保后端服务已启动
- 检查端口 8808 是否被占用
- 查看后端日志是否有错误

### ❌ 问题：语音录音失败

**H5 端**:
- Chrome 需要 HTTPS 才能使用麦克风（本地 localhost 除外）
- 检查浏览器是否授予麦克风权限

**小程序端**:
- 检查是否在真机上测试（模拟器可能不支持）
- manifest.json 中需要配置录音权限

**APP 端**:
- 检查是否授予应用录音权限
- Android 需要在 manifest.json 中配置权限

### ❌ 问题：语音播放失败

**检查**:
```bash
# 测试语音合成接口
curl -X POST http://localhost:8808/api/voice \
  -H "Content-Type: application/json" \
  -d '{"text":"你好","useRealAI":true,"voice":"Cherry"}'

# 应该返回包含 audio_url 的 JSON
```

**解决方案**:
- 确认后端 TTS 服务正常
- 检查 QWEN_TTS_API_KEY 是否配置
- 查看后端日志

### ❌ 问题：跨域错误（H5）

**现象**: 浏览器控制台显示 CORS 错误

**解决方案 1** - 后端已配置 CORS，重启后端:
```bash
# 重启后端服务
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8808
```

**解决方案 2** - 配置代理（manifest.json）:
```json
{
  "h5": {
    "devServer": {
      "proxy": {
        "/api": {
          "target": "http://localhost:8808",
          "changeOrigin": true
        }
      }
    }
  }
}
```

然后修改 `envConfig.js`:
```javascript
API_BASE_URL: '/api'  // 使用相对路径
```

## 六、性能优化建议

### 提升响应速度

1. **使用流式对话**（后续支持）
   - 可以边生成边显示
   - 减少等待时间

2. **语音缓存**
   - 相同文本的语音可以缓存
   - 减少 TTS 调用

3. **历史消息分页**
   - 只加载最近的消息
   - 按需加载更多历史

### 减少网络请求

1. **批量操作**
   - 合并多个小请求
   - 使用 WebSocket（后续支持）

2. **本地缓存**
   - 缓存常用回复
   - 缓存音频文件

## 七、下一步开发建议

### 功能扩展

1. **WebSocket 支持**
   - 实时双向通信
   - 流式对话

2. **多会话管理**
   - 创建多个对话
   - 会话列表
   - 会话切换

3. **消息类型扩展**
   - 图片消息
   - 文件消息
   - 位置消息

4. **个性化设置**
   - 主题切换
   - 字体大小
   - 语音速度

### UI 优化

1. **加载动画**
   - 骨架屏
   - 加载进度

2. **错误提示**
   - 友好的错误信息
   - 重试机制

3. **无障碍优化**
   - 语音朗读
   - 高对比度模式

## 八、技术支持

### 查看日志

**后端日志**:
```bash
# 实时查看日志
tail -f logs/app.log

# 或使用日志查看脚本
./view_logs.sh
```

**前端日志**:
- H5: 浏览器控制台
- 小程序: 微信开发者工具控制台
- APP: HBuilderX 控制台

### 调试模式

在 `envConfig.js` 中启用调试:
```javascript
export const envConfig = {
  DEBUG: true,  // 启用调试模式
  LOG_LEVEL: 'debug',  // 日志级别
  // ...
};
```

### 获取帮助

1. 查看 README.md
2. 查看 API 文档: http://localhost:8808/docs
3. 检查后端日志: `logs/app.log`
4. 提交 Issue

---

**祝你使用愉快！** 🎉
