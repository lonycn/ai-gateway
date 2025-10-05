# 语音消息完整解决方案

## 方案对比

### 方案 A：阿里云 OSS 存储（推荐）⭐️

**优点**：
- ✅ 音频文件存储在云端，可靠性高
- ✅ 播放流畅，支持 CDN 加速
- ✅ 支持大规模并发访问
- ✅ 自动备份和容灾
- ✅ 可设置过期自动删除，节省存储

**缺点**：
- ❌ 需要配置阿里云 OSS
- ❌ 有一定的存储和流量成本（很低）

**流程**：
```
录音 → 上传到后端 → 识别文字 → 上传 OSS → 返回 URL → 保存消息（文字+音频URL） → 显示和播放
```

**成本估算**（按 10000 条语音/月）：
- 存储：10000 × 100KB ≈ 1GB × ¥0.12/GB/月 ≈ ¥0.12
- 流量：10000 × 100KB × 2次播放 ≈ 2GB × ¥0.5/GB ≈ ¥1
- **月成本约 ¥1-2**

---

### 方案 B：本地存储 + Nginx

**优点**：
- ✅ 实现简单，无额外成本
- ✅ 完全可控

**缺点**：
- ❌ 服务器存储压力大
- ❌ 需要配置 Nginx 静态文件服务
- ❌ 无 CDN 加速，大量访问时性能差
- ❌ 需要手动备份

**流程**：
```
录音 → 上传到后端 → 识别文字 → 保存到本地 uploads/ → 返回访问路径 → 显示和播放
```

---

### 方案 C：仅识别不保留语音

**优点**：
- ✅ 最简单
- ✅ 无存储成本

**缺点**：
- ❌ 用户无法回放语音
- ❌ 用户体验差

**流程**：
```
录音 → 上传到后端 → 识别文字 → 删除音频 → 仅保存文字 → 显示文字
```

---

## 推荐方案：阿里云 OSS

### 实现步骤

#### 1. 后端集成 OSS

**安装依赖**：
```bash
pip install oss2
```

**配置环境变量**（`.env`）：
```env
# 阿里云 OSS 配置
ALICLOUD_OSS_ENDPOINT=oss-cn-hangzhou.aliyuncs.com
ALICLOUD_OSS_ACCESS_KEY_ID=your_access_key_id
ALICLOUD_OSS_ACCESS_KEY_SECRET=your_access_key_secret
ALICLOUD_OSS_BUCKET_NAME=ai-gateway-voice
ALICLOUD_OSS_VOICE_PATH=voice/  # 语音文件存储路径前缀
```

**创建 OSS 服务**（`app/services/oss_service.py`）：
```python
import oss2
from datetime import datetime
import hashlib
from app.core.config import settings

class OSSService:
    def __init__(self):
        self.auth = oss2.Auth(
            settings.ALICLOUD_OSS_ACCESS_KEY_ID,
            settings.ALICLOUD_OSS_ACCESS_KEY_SECRET
        )
        self.bucket = oss2.Bucket(
            self.auth,
            settings.ALICLOUD_OSS_ENDPOINT,
            settings.ALICLOUD_OSS_BUCKET_NAME
        )

    async def upload_voice(self, audio_bytes: bytes, user_id: str = "default") -> str:
        """上传语音文件到 OSS，返回访问 URL"""
        # 生成唯一文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        hash_key = hashlib.md5(audio_bytes).hexdigest()[:8]
        filename = f"{settings.ALICLOUD_OSS_VOICE_PATH}{user_id}/{timestamp}_{hash_key}.mp3"

        # 上传到 OSS
        self.bucket.put_object(filename, audio_bytes)

        # 返回访问 URL
        url = f"https://{settings.ALICLOUD_OSS_BUCKET_NAME}.{settings.ALICLOUD_OSS_ENDPOINT}/{filename}"
        return url

oss_service = OSSService()
```

**修改 ASR 路由**（`app/api/routes/asr.py`）：
```python
@router.post("/asr/upload")
async def recognize_upload(
    file: UploadFile = File(...),
    language: str = "zh-cn",
    sample_rate: int = 16000,
    save_audio: bool = True  # 是否保存音频
):
    """语音识别 + OSS 存储"""
    try:
        # 读取音频文件
        audio_bytes = await file.read()

        # 语音识别
        audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
        format = "mp3" if file.filename.endswith(".mp3") else "wav"

        result = await qwen_asr.recognize(
            audio_data=audio_base64,
            format=format,
            sample_rate=sample_rate
        )

        # 上传到 OSS（可选）
        audio_url = None
        if save_audio:
            from app.services.oss_service import oss_service
            audio_url = await oss_service.upload_voice(audio_bytes)

        if result.get("success"):
            return {
                "success": True,
                "result": {
                    "text": result["text"],
                    "confidence": result.get("confidence", 0.0),
                    "audioUrl": audio_url,  # OSS 访问链接
                    "filename": file.filename,
                },
            }
        else:
            return {"success": False, "error": result.get("error")}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

#### 2. 前端上传和播放

**修改 chat2.vue**（上传语音识别）：
```javascript
async handleVoiceRecord(audioPath) {
    console.log('收到语音录制:', audioPath);

    if (!this.wsConnected) {
        this.showError('未连接到服务器');
        return;
    }

    // 显示上传中
    uni.showLoading({ title: '识别中...' });

    try {
        // 上传音频文件到后端
        const uploadResult = await uni.uploadFile({
            url: 'http://localhost:8808/api/asr/upload',
            filePath: audioPath,
            name: 'file',
            formData: {
                'language': 'zh-cn',
                'sample_rate': '16000',
                'save_audio': 'true'
            }
        });

        const response = JSON.parse(uploadResult.data);
        uni.hideLoading();

        if (response.success) {
            const recognizedText = response.result.text;
            const audioUrl = response.result.audioUrl;

            // 添加用户语音消息
            const userMessage = {
                id: Date.now(),
                role: 'user',
                content: recognizedText,  // 显示识别的文字
                timestamp: Date.now(),
                type: 'voice',            // 标记为语音消息
                audioUrl: audioUrl,       // 音频播放链接
                audioPath: audioPath      // 本地路径（可选）
            };
            this.messages.push(userMessage);

            // 将识别的文字发送给 AI
            this.handleSend(recognizedText);
        } else {
            this.showError('语音识别失败');
        }
    } catch (error) {
        uni.hideLoading();
        console.error('上传失败:', error);
        this.showError('上传失败');
    }
}
```

**修改 MessageBubble.vue**（支持语音播放）：
```vue
<template>
    <view class="message-bubble" :class="'message-' + role">
        <!-- 用户消息 -->
        <view v-if="role === 'user'" class="bubble-container user-bubble">
            <view class="bubble-content">
                <!-- 语音消息 -->
                <view v-if="message.type === 'voice'" class="voice-message">
                    <view class="voice-play-btn" @tap="playVoice">
                        <text class="cuIcon-voice" v-if="!playing"></text>
                        <text class="cuIcon-loading" v-else></text>
                    </view>
                    <text class="voice-text">{{ message.content }}</text>
                </view>
                <!-- 文字消息 -->
                <text v-else class="bubble-text">{{ message.content }}</text>
            </view>
            <view class="bubble-avatar">
                <text class="cuIcon-people"></text>
            </view>
        </view>

        <!-- AI 消息（同上） -->
    </view>
</template>

<script>
export default {
    data() {
        return {
            playing: false,
            audioContext: null
        };
    },
    methods: {
        playVoice() {
            if (!this.message.audioUrl) {
                uni.showToast({ title: '音频不可用', icon: 'none' });
                return;
            }

            if (this.playing) {
                // 停止播放
                if (this.audioContext) {
                    this.audioContext.stop();
                    this.audioContext.destroy();
                    this.audioContext = null;
                }
                this.playing = false;
            } else {
                // 开始播放
                this.audioContext = uni.createInnerAudioContext();
                this.audioContext.src = this.message.audioUrl;
                this.audioContext.onPlay(() => {
                    this.playing = true;
                });
                this.audioContext.onEnded(() => {
                    this.playing = false;
                });
                this.audioContext.onError((err) => {
                    console.error('播放失败:', err);
                    this.playing = false;
                    uni.showToast({ title: '播放失败', icon: 'none' });
                });
                this.audioContext.play();
            }
        }
    }
};
</script>

<style scoped>
.voice-message {
    display: flex;
    align-items: center;
    gap: 8px;
}

.voice-play-btn {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.2);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
}

.voice-play-btn text {
    font-size: 20px;
    color: #fff;
}

.voice-text {
    font-size: 14px;
    color: #fff;
}
</style>
```

#### 3. 阿里云 OSS 配置

1. **登录阿里云控制台**
2. **开通 OSS 服务**
3. **创建 Bucket**：
   - 名称：`ai-gateway-voice`
   - 区域：选择就近区域（如杭州）
   - 读写权限：公共读
4. **获取 AccessKey**：
   - 访问控制 RAM → 创建用户 → 获取 AccessKey
5. **配置跨域 CORS**（允许前端访问）：
   - 来源：`*`
   - 方法：`GET, POST, PUT, DELETE`
   - 允许 Headers：`*`

---

## 方案 B：本地存储（备选）

如果不想用 OSS，可以使用本地存储：

**后端**（`app/api/routes/asr.py`）：
```python
import os
from datetime import datetime

UPLOAD_DIR = "uploads/voice"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/asr/upload")
async def recognize_upload(file: UploadFile = File(...)):
    # 保存文件
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    with open(filepath, "wb") as f:
        f.write(await file.read())

    # 识别...

    return {
        "success": True,
        "result": {
            "text": recognized_text,
            "audioUrl": f"http://localhost:8808/uploads/voice/{filename}"
        }
    }
```

**配置 Nginx/FastAPI 静态文件服务**：
```python
# app/main.py
from fastapi.staticfiles import StaticFiles

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
```

---

## 总结

| 方案 | 推荐度 | 成本 | 实现复杂度 | 播放体验 |
|------|--------|------|-----------|---------|
| 阿里云 OSS | ⭐️⭐️⭐️⭐️⭐️ | 很低（¥1-2/月） | 中 | 优秀 |
| 本地存储 | ⭐️⭐️⭐️ | 无 | 低 | 一般 |
| 仅识别 | ⭐️⭐️ | 无 | 最低 | 无播放 |

**建议**：使用阿里云 OSS，成本极低，体验最好。
