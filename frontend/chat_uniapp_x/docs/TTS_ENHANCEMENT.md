# TTS 增强功能

本文档说明前端 AI 语音播放控件的三个增强功能。

## 增强内容

### 1. 显示音频时长

在语音播放控件的右侧显示音频时长。

**实现细节**：
- 使用 `InnerAudioContext.onCanplay()` 事件获取音频时长
- 通过 `formatTTSDuration()` 方法格式化时长：
  - 小于 60 秒：显示为 `{秒}"`（如 `5"`）
  - 大于等于 60 秒：显示为 `{分}:{秒}`（如 `2:35`）
- 时长显示在播放按钮右侧，使用半透明白色文字

**示例**：
```
[🔊 语音播放 15"]
[🔊 播放中... 2:35]
```

### 2. 播放中显示暂停图标

播放中的图标从加载动画改为暂停样式。

**实现细节**：
- 未播放时：显示 `cuIcon-sound`（音量图标）
- 播放中时：显示 `cuIcon-suspend`（暂停图标）
- 移除了旋转动画的 `cuIconfont-spin` 类

**对比**：
```
// 之前
未播放: 🔊  播放中: ⏳（旋转加载）

// 之后
未播放: 🔊  播放中: ⏸️（暂停）
```

### 3. TTS 模式配置

支持两种 TTS 播放模式：批量模式和流式模式。

**配置方式**：
在 `envConfig.js` 中添加：
```javascript
TTS_MODE: "batch",  // "batch" 或 "streaming"
```

**模式说明**：

#### 批量模式（batch）- 默认
- 完整生成音频后再播放
- 等待时间：2-5 秒（取决于文本长度）
- 优势：音质稳定，兼容性好
- 适用：短文本、对延迟不敏感的场景

#### 流式模式（streaming）- 预留接口
- 边生成边播放，降低感知延迟
- 等待时间：<1 秒即可开始播放
- 优势：快速响应，用户体验更好
- 状态：后端已支持，前端预留接口

**代码结构**：
```javascript
async playTTS() {
    if (this.ttsMode === 'streaming') {
        await this.playTTSStreaming();  // 流式播放（预留）
    } else {
        await this.playTTSBatch();      // 批量播放（当前实现）
    }
}
```

## 技术实现

### 前端组件更新

**文件**：`frontend/chat_uniapp_x/components/chat/MessageBubble.vue`

**主要变更**：

1. **模板部分**：
```vue
<view class="voice-play-control" @tap="toggleTTSPlay">
    <text v-if="!ttsPlaying" class="cuIcon-sound"></text>
    <text v-else class="cuIcon-suspend"></text>
    <text class="voice-play-text">{{ ttsPlaying ? '播放中...' : '语音播放' }}</text>
    <text v-if="ttsDuration > 0" class="voice-duration-text">
        {{ formatTTSDuration(ttsDuration) }}
    </text>
</view>
```

2. **数据属性**：
```javascript
data() {
    return {
        ttsDuration: 0,           // 音频时长（秒）
        ttsMode: envConfig.TTS_MODE || 'batch'
    };
}
```

3. **方法实现**：
```javascript
// 格式化 TTS 时长
formatTTSDuration(duration) {
    if (!duration) return '0"';
    const totalSeconds = Math.round(duration);
    if (totalSeconds < 60) {
        return `${totalSeconds}"`;
    }
    const minutes = Math.floor(totalSeconds / 60);
    const seconds = totalSeconds % 60;
    return `${minutes}:${String(seconds).padStart(2, '0')}`;
}

// 批量模式播放
async playTTSBatch() {
    const response = await uni.request({
        url: `${envConfig.API_BASE_URL}/api/voice`,
        method: 'POST',
        data: {
            text: this.message.content,
            voice: envConfig.TTS_VOICE,
            useRealAI: true,
            streaming: false
        },
        responseType: 'arraybuffer'
    });

    // 创建音频上下文
    this.ttsAudioContext = uni.createInnerAudioContext();
    this.ttsAudioContext.src = tempFilePath;

    // 监听 canplay 事件获取时长
    this.ttsAudioContext.onCanplay(() => {
        this.ttsDuration = this.ttsAudioContext.duration;
    });

    this.ttsAudioContext.play();
}
```

### 样式优化

```css
.voice-duration-text {
    margin-left: 8px;
    font-size: 12px;
    color: rgba(255, 255, 255, 0.8);
    font-weight: 400;
}
```

## 后端支持

### 现有实现

**文件**：`app/api/routes/voice.py`

后端已经在 `VoiceRequest` 模型中定义了 `streaming` 参数：

```python
class VoiceRequest(BaseModel):
    message: Optional[str] = None
    text: Optional[str] = None
    useRealAI: bool = False
    streaming: bool = False  # 已定义但未实际使用
    voice: Optional[str] = None
```

### 未来流式支持

要实现真正的流式 TTS，需要：

1. **后端改造**：
   - 修改 `qwen_service.py` 的 `synthesize()` 方法
   - 将 `stream=False` 改为 `stream=True`
   - 使用 `StreamingResponse` 返回音频块

2. **前端适配**：
   - 实现 `playTTSStreaming()` 方法
   - 使用 `uni.downloadFile` 或 WebSocket 接收音频块
   - 边下载边播放（可能需要分段播放或使用 MediaSource API）

## 配置说明

### envConfig.js 完整 TTS 配置

```javascript
// TTS (文字转语音) 配置
ENABLE_TTS: true,           // 是否启用 TTS 功能
AUTO_PLAY_TTS: false,       // 是否自动播放 AI 回复的语音
TTS_VOICE: "Cherry",        // 默认语音
TTS_MODE: "batch",          // TTS 模式: "streaming" 或 "batch"
```

### .env.example 说明

```bash
# Frontend TTS Configuration (envConfig.js)
# - ENABLE_TTS: true/false - Enable TTS functionality
# - AUTO_PLAY_TTS: true/false - Auto-play AI voice responses
# - TTS_VOICE: Voice name (e.g., "Cherry", "Ethan")
# - TTS_MODE: "batch" or "streaming"
#   * batch: Generate complete audio then play (lower latency perception)
#   * streaming: Stream audio chunks (future feature, currently uses batch mode)
```

## 用户体验

### 交互流程

1. **AI 回复完成**
   - 气泡底部显示语音播放控件
   - 初始状态：🔊 语音播放

2. **点击播放**
   - 图标变为：⏸️ 播放中...
   - 右侧显示时长（如 15"）
   - 音频开始播放

3. **播放中点击**
   - 暂停播放
   - 图标恢复为：🔊 语音播放
   - 时长保留显示

4. **播放完成**
   - 自动恢复初始状态
   - 可重新播放

### 视觉效果

```
┌────────────────────────────────────────┐
│ 🤖 这是一段 AI 回复内容...              │
│ ────────────────────────────────────── │
│ [🔊 语音播放 15"]                       │
│ ────────────────────────────────────── │
│ 📋 复制    🔄 重试                      │
└────────────────────────────────────────┘
```

播放中：
```
┌────────────────────────────────────────┐
│ 🤖 这是一段 AI 回复内容...              │
│ ────────────────────────────────────── │
│ [⏸️ 播放中... 15"]                     │
│ ────────────────────────────────────── │
│ 📋 复制    🔄 重试                      │
└────────────────────────────────────────┘
```

## 后续优化建议

1. **流式 TTS 实现**：
   - 后端启用流式返回
   - 前端实现音频流播放
   - 降低首字节时间（TTFB）

2. **播放进度条**：
   - 显示当前播放位置
   - 支持拖动跳转

3. **播放速度控制**：
   - 0.5x、1x、1.5x、2x 速度切换
   - 记住用户偏好

4. **音频缓存**：
   - 缓存已播放的音频
   - 重复播放无需重新请求

5. **错误重试**：
   - TTS 失败自动重试
   - 超时提示用户

## 相关文件

- `frontend/chat_uniapp_x/components/chat/MessageBubble.vue` - TTS 播放控件
- `frontend/chat_uniapp_x/envConfig.js` - 前端配置
- `app/api/routes/voice.py` - TTS 后端接口
- `app/services/qwen_service.py` - Qwen TTS 服务
- `.env.example` - 环境变量说明

## 更新日志

**2025-01-XX**：
- ✅ 添加音频时长显示
- ✅ 更改播放中图标为暂停样式
- ✅ 添加 TTS 模式配置（batch/streaming）
- ✅ 优化控件样式和交互
- 📝 预留流式 TTS 接口
