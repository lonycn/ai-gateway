<template>
    <view :class="['message-bubble', 'message-' + role]">
        <!-- 用户消息 -->
        <view v-if="role === 'user'" class="bubble-container user-bubble">
            <view class="bubble-avatar user-avatar">
                <text class="cuIcon-people"></text>
            </view>
            <view class="bubble-content">
                <!-- 语音消息 -->
                <view v-if="message.type === 'voice'" class="voice-message-user">
                    <view class="voice-header">
                        <view class="voice-play-btn-user" @tap="playVoice" :class="{ 'disabled': !message.audioPath && !message.audioUrl }">
                            <text v-if="!playing" class="cuIcon-voice"></text>
                            <text v-else class="cuIcon-loading2 cuIconfont-spin"></text>
                        </view>
                        <text class="voice-duration">{{ formatDuration(message.duration) }}</text>
                    </view>

                    <!-- 识别状态 -->
                    <view v-if="message.recognizing" class="voice-recognizing">
                        <view class="recognizing-dot"></view>
                        <text class="recognizing-text">识别中...</text>
                    </view>

                    <!-- 识别结果 -->
                    <view class="voice-text-wrapper" v-if="message.content && !message.recognizing">
                        <text class="voice-recognized-text">{{ message.content }}</text>
                    </view>

                    <text class="voice-time">{{ formatTime(message.timestamp) }}</text>
                </view>
                <!-- 普通文字消息 -->
                <text v-else class="bubble-text">{{ message.content }}</text>
            </view>
        </view>

        <!-- AI 消息 -->
        <view v-else class="bubble-container ai-bubble">
            <AiAvatar />
            <view class="bubble-content">
                <!-- Markdown 渲染 -->
                <rich-text class="bubble-text markdown-content" :nodes="renderedContent"></rich-text>

                <!-- 语音播放控件（在操作按钮上方） -->
                <view v-if="enableTTS && !loading && message.content" class="voice-player">
                    <view class="voice-play-control" @tap="toggleTTSPlay">
                        <text v-if="!ttsPlaying" class="cuIcon-sound"></text>
                        <text v-else class="cuIcon-suspend"></text>
                        <text class="voice-play-text">{{ ttsPlaying ? '播放中...' : '语音播放' }}</text>
                        <text v-if="ttsDuration > 0" class="voice-duration-text">{{ formatTTSDuration(ttsDuration) }}</text>
                    </view>
                </view>

                <!-- 操作按钮 -->
                <view class="bubble-actions" v-if="!loading && message.content">
                    <view class="action-btn" @tap="onCopy">
                        <text class="cuIcon-copy"></text>
                        <text class="action-text">复制</text>
                    </view>
                    <view class="action-btn" @tap="onRetry">
                        <text class="cuIcon-refresh"></text>
                        <text class="action-text">重试</text>
                    </view>
                </view>
            </view>
        </view>

        <!-- 加载状态 -->
        <view v-if="loading && role === 'ai'" class="loading-indicator">
            <view class="loading-dot"></view>
            <view class="loading-dot"></view>
            <view class="loading-dot"></view>
        </view>
    </view>
</template>

<script>
import AiAvatar from './AiAvatar.vue';
import { envConfig } from '@/envConfig.js';

export default {
    name: 'MessageBubble',
    components: {
        AiAvatar
    },
    props: {
        message: {
            type: Object,
            required: true,
            default: () => ({
                content: '',
                role: 'ai',
                timestamp: Date.now()
            })
        },
        role: {
            type: String,
            default: 'ai'
        },
        loading: {
            type: Boolean,
            default: false
        }
    },
    data() {
        return {
            playing: false,
            audioContext: null,
            ttsPlaying: false,
            ttsAudioContext: null,
            ttsDuration: 0,
            ttsStopRequested: false,  // 流式播放停止标志
            enableTTS: envConfig.ENABLE_TTS,
            autoPlayTTS: envConfig.AUTO_PLAY_TTS,
            ttsMode: envConfig.TTS_MODE || 'batch'
        };
    },
    computed: {
        /**
         * 渲染 Markdown 内容
         */
        renderedContent() {
            if (!this.message.content) return '';

            let html = this.message.content;

            // 转义 HTML 特殊字符
            html = html
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;');

            // 代码块 ```code``` (必须在行内代码之前处理)
            html = html.replace(/```([\s\S]*?)```/g, '<pre style="background:#f5f5f5;padding:8px;border-radius:4px;overflow-x:auto;margin:8px 0;"><code>$1</code></pre>');

            // 行内代码 `code`
            html = html.replace(/`([^`]+)`/g, '<code style="background:#f5f5f5;padding:2px 6px;border-radius:3px;font-family:monospace;font-size:90%;">$1</code>');

            // 标题 (必须在粗体之前处理，避免 ## 被误处理)
            // h1: # 标题
            html = html.replace(/^# (.+)$/gm, '<h1 style="font-size:20px;font-weight:bold;margin:12px 0 8px 0;color:#333;">$1</h1>');
            // h2: ## 标题
            html = html.replace(/^## (.+)$/gm, '<h2 style="font-size:18px;font-weight:bold;margin:10px 0 6px 0;color:#333;">$1</h2>');
            // h3: ### 标题
            html = html.replace(/^### (.+)$/gm, '<h3 style="font-size:16px;font-weight:bold;margin:8px 0 4px 0;color:#333;">$1</h3>');

            // 粗体 **text** 或 __text__
            html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
            html = html.replace(/__([^_]+)__/g, '<strong>$1</strong>');

            // 斜体 *text* 或 _text_ (必须在列表之后处理)
            html = html.replace(/\*([^*\n]+)\*/g, '<em>$1</em>');
            html = html.replace(/_([^_\n]+)_/g, '<em>$1</em>');

            // 无序列表 - item 或 * item
            html = html.replace(/^[\-\*] (.+)$/gm, '<div style="margin:4px 0;padding-left:16px;position:relative;"><span style="position:absolute;left:0;">•</span>$1</div>');

            // 有序列表 1. item
            html = html.replace(/^(\d+)\. (.+)$/gm, '<div style="margin:4px 0;padding-left:20px;position:relative;"><span style="position:absolute;left:0;font-weight:500;">$1.</span>$2</div>');

            // 链接 [text](url)
            html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" style="color:#667eea;text-decoration:underline;">$1</a>');

            // 分割线 --- 或 ***
            html = html.replace(/^[\-\*]{3,}$/gm, '<hr style="border:none;border-top:1px solid rgba(102,126,234,0.2);margin:12px 0;">');

            // 换行符转换为 <br>
            html = html.replace(/\n/g, '<br>');

            return html;
        }
    },
    watch: {
        // 监听消息内容变化，实现自动播放
        'message.content'(newContent, oldContent) {
            if (this.role === 'ai' && this.enableTTS && this.autoPlayTTS) {
                // AI 消息内容首次出现时自动播放
                if (newContent && !oldContent && !this.loading) {
                    setTimeout(() => {
                        this.playTTS();
                    }, 500); // 延迟500ms开始播放
                }
            }
        }
    },
    beforeUnmount() {
        // 组件销毁时停止播放
        this.stopAudio();
        this.stopTTS();
    },
    methods: {
        /**
         * 播放/停止语音
         */
        playVoice() {
            // 优先使用 audioUrl（远程），其次使用 audioPath（本地）
            const audioSource = this.message.audioUrl || this.message.audioPath;

            if (!audioSource) {
                uni.showToast({
                    title: '音频不可用',
                    icon: 'none'
                });
                return;
            }

            if (this.playing) {
                // 停止播放
                this.stopAudio();
            } else {
                // 开始播放
                this.startAudio(audioSource);
            }
        },

        /**
         * 开始播放音频
         */
        startAudio(audioSource) {
            try {
                this.audioContext = uni.createInnerAudioContext();
                this.audioContext.src = audioSource;

                this.audioContext.onPlay(() => {
                    console.log('音频开始播放');
                    this.playing = true;
                });

                this.audioContext.onEnded(() => {
                    console.log('音频播放完成');
                    this.playing = false;
                    this.audioContext.destroy();
                    this.audioContext = null;
                });

                this.audioContext.onError((err) => {
                    console.error('音频播放失败:', err);
                    this.playing = false;
                    this.audioContext.destroy();
                    this.audioContext = null;
                    uni.showToast({
                        title: '播放失败',
                        icon: 'none'
                    });
                });

                this.audioContext.play();
            } catch (error) {
                console.error('创建音频上下文失败:', error);
                this.playing = false;
                uni.showToast({
                    title: '播放失败',
                    icon: 'none'
                });
            }
        },

        /**
         * 停止播放音频
         */
        stopAudio() {
            if (this.audioContext) {
                this.audioContext.stop();
                this.audioContext.destroy();
                this.audioContext = null;
            }
            this.playing = false;
        },

        /**
         * 复制消息
         */
        onCopy() {
            uni.setClipboardData({
                data: this.message.content,
                success: () => {
                    uni.showToast({
                        title: '已复制',
                        icon: 'success',
                        duration: 1500
                    });
                }
            });
            this.$emit('copy', this.message);
        },

        /**
         * 重试
         */
        onRetry() {
            this.$emit('retry', this.message);
        },

        /**
         * 格式化时长（毫秒 → 秒）
         */
        formatDuration(duration) {
            if (!duration) return '0"';
            const seconds = Math.round(duration / 1000);
            return `${seconds}"`;
        },

        /**
         * 格式化 TTS 时长（秒 → 分:秒 或 秒）
         */
        formatTTSDuration(duration) {
            if (!duration) return '0"';
            const totalSeconds = Math.round(duration);
            if (totalSeconds < 60) {
                return `${totalSeconds}"`;
            }
            const minutes = Math.floor(totalSeconds / 60);
            const seconds = totalSeconds % 60;
            return `${minutes}:${String(seconds).padStart(2, '0')}`;
        },

        /**
         * 格式化时间
         */
        formatTime(timestamp) {
            if (!timestamp) return '';
            const date = new Date(timestamp);
            const hours = String(date.getHours()).padStart(2, '0');
            const minutes = String(date.getMinutes()).padStart(2, '0');
            return `${hours}:${minutes}`;
        },

        /**
         * 切换 TTS 播放/停止
         */
        toggleTTSPlay() {
            if (this.ttsPlaying) {
                this.stopTTS();
            } else {
                this.playTTS();
            }
        },

        /**
         * 播放 TTS 语音
         */
        async playTTS() {
            if (!this.message.content || this.ttsPlaying) {
                return;
            }

            try {
                this.ttsPlaying = true;
                this.ttsStopRequested = false;  // 重置停止标志
                this.ttsDuration = 0;  // 重置时长

                // 根据 TTS 模式选择不同的播放策略
                if (this.ttsMode === 'streaming') {
                    // 流式模式：边生成边播放（分句播放）
                    await this.playTTSStreaming();
                } else {
                    // 批量模式：生成完成后播放
                    await this.playTTSBatch();
                }
            } catch (error) {
                console.error('[TTS] 语音合成失败:', error);
                this.ttsPlaying = false;
                uni.showToast({
                    title: '语音合成失败',
                    icon: 'none'
                });
            }
        },

        /**
         * 批量模式 TTS 播放
         */
        async playTTSBatch() {
            // 调用后端 TTS 接口
            const response = await uni.request({
                url: `${envConfig.API_BASE_URL}/api/voice`,
                method: 'POST',
                data: {
                    text: this.message.content,
                    voice: envConfig.TTS_VOICE,
                    useRealAI: true,
                    streaming: false
                },
                responseType: 'arraybuffer',
                timeout: 30000
            });

            if (response.statusCode === 200 && response.data) {
                // 将 arraybuffer 转换为临时文件
                const tempFilePath = await this.saveTempAudioFile(response.data);

                // 播放音频
                this.ttsAudioContext = uni.createInnerAudioContext();
                this.ttsAudioContext.src = tempFilePath;

                this.ttsAudioContext.onCanplay(() => {
                    // 获取音频时长
                    this.ttsDuration = this.ttsAudioContext.duration;
                    console.log('[TTS] 音频时长:', this.ttsDuration);
                });

                this.ttsAudioContext.onPlay(() => {
                    console.log('[TTS] 开始播放');
                });

                this.ttsAudioContext.onEnded(() => {
                    console.log('[TTS] 播放完成');
                    this.ttsPlaying = false;
                    this.ttsAudioContext.destroy();
                    this.ttsAudioContext = null;
                });

                this.ttsAudioContext.onError((err) => {
                    console.error('[TTS] 播放失败:', err);
                    this.ttsPlaying = false;
                    this.ttsAudioContext.destroy();
                    this.ttsAudioContext = null;
                    uni.showToast({
                        title: '播放失败',
                        icon: 'none'
                    });
                });

                this.ttsAudioContext.play();
            } else {
                throw new Error('TTS 请求失败');
            }
        },

        /**
         * 流式模式 TTS 播放（分句合成播放 + 预加载优化）
         */
        async playTTSStreaming() {
            console.log('[TTS] 使用流式模式 - 分句合成播放 + 预加载');

            // 将文本分句（按句号、问号、感叹号、换行符分割）
            const sentences = this.splitIntoSentences(this.message.content);
            console.log(`[TTS] 分割为 ${sentences.length} 个句子:`, sentences);

            if (sentences.length === 0) {
                console.warn('[TTS] 没有有效句子，使用批量模式');
                await this.playTTSBatch();
                return;
            }

            // 如果只有一句，直接使用批量模式
            if (sentences.length === 1) {
                await this.playTTSBatch();
                return;
            }

            // 预加载队列：存储合成中的Promise
            const synthesisQueue = new Map();

            // 预加载函数
            const preloadSentence = async (index) => {
                if (index >= sentences.length) return null;
                if (synthesisQueue.has(index)) return synthesisQueue.get(index);

                const sentence = sentences[index];
                if (!sentence.trim()) return null;

                console.log(`[TTS] 预加载第 ${index + 1}/${sentences.length} 句: ${sentence.substring(0, 20)}...`);

                const promise = uni.request({
                    url: `${envConfig.API_BASE_URL}/api/voice`,
                    method: 'POST',
                    data: {
                        text: sentence,
                        voice: envConfig.TTS_VOICE,
                        useRealAI: true,
                        streaming: true
                    },
                    responseType: 'arraybuffer',
                    timeout: 20000
                }).then(response => {
                    if (response.statusCode === 200 && response.data) {
                        return this.saveTempAudioFile(response.data);
                    } else {
                        throw new Error(`合成失败: HTTP ${response.statusCode}`);
                    }
                }).catch(error => {
                    console.error(`[TTS] 第 ${index + 1} 句合成失败:`, error);
                    return null;
                });

                synthesisQueue.set(index, promise);
                return promise;
            };

            // 预加载前2句
            preloadSentence(0);
            if (sentences.length > 1) {
                preloadSentence(1);
            }

            // 逐句播放（边播放边预加载下一句）
            for (let i = 0; i < sentences.length; i++) {
                // 检查是否请求停止
                if (this.ttsStopRequested) {
                    console.log('[TTS] 流式播放被中断');
                    break;
                }

                const sentence = sentences[i];

                // 跳过空句子
                if (!sentence.trim()) continue;

                console.log(`[TTS] 播放第 ${i + 1}/${sentences.length} 句`);

                try {
                    // 获取已预加载的音频文件路径
                    const tempFilePath = await synthesisQueue.get(i);

                    if (!tempFilePath) {
                        console.warn(`[TTS] 第 ${i + 1} 句音频不可用，跳过`);
                        continue;
                    }

                    // 检查是否请求停止
                    if (this.ttsStopRequested) {
                        console.log('[TTS] 流式播放被中断');
                        break;
                    }

                    // 预加载下一句（在播放当前句的同时）
                    if (i + 2 < sentences.length) {
                        preloadSentence(i + 2);
                    }

                    // 播放当前句子（同步等待播放完成）
                    await this.playAudioSync(tempFilePath);

                } catch (error) {
                    console.error(`[TTS] 第 ${i + 1} 句播放失败:`, error);
                    // 继续播放下一句
                }
            }

            // 全部播放完成
            console.log('[TTS] 流式播放完成');
            this.ttsPlaying = false;
        },

        /**
         * 将文本分割成句子（优化版：过滤过短文本、合并短句）
         */
        splitIntoSentences(text) {
            if (!text) return [];

            // 按句号、问号、感叹号、换行符分割，保留分隔符
            const sentences = text.split(/([。！？\.\?!\n]+)/).filter(s => s.trim());

            // 重新组合句子和标点
            const rawSentences = [];
            for (let i = 0; i < sentences.length; i += 2) {
                const sentence = sentences[i];
                const punctuation = sentences[i + 1] || '';
                const combined = (sentence + punctuation).trim();
                if (combined) {
                    rawSentences.push(combined);
                }
            }

            // 过滤和合并：过短的句子（<5字）合并到前一句
            const result = [];
            let buffer = '';

            for (let i = 0; i < rawSentences.length; i++) {
                const sentence = rawSentences[i];

                // 移除标点后的纯文本长度
                const textLength = sentence.replace(/[。！？\.\?!\n\s]+/g, '').length;

                if (textLength < 5) {
                    // 过短的句子加入缓冲区
                    buffer += sentence;
                } else {
                    // 正常长度的句子
                    if (buffer) {
                        // 如果有缓冲区内容，合并
                        result.push(buffer + sentence);
                        buffer = '';
                    } else {
                        result.push(sentence);
                    }
                }
            }

            // 处理剩余的缓冲区内容
            if (buffer) {
                if (result.length > 0) {
                    // 合并到最后一句
                    result[result.length - 1] += buffer;
                } else {
                    // 如果整段都是短句，作为一句
                    result.push(buffer);
                }
            }

            // 最后过滤掉仍然过短的句子（纯标点或空白）
            return result.filter(s => {
                const textLength = s.replace(/[。！？\.\?!\n\s]+/g, '').length;
                return textLength >= 2;  // 至少2个字符
            });
        },

        /**
         * 同步播放音频（Promise 封装）
         */
        playAudioSync(audioPath) {
            return new Promise((resolve, reject) => {
                const audioContext = uni.createInnerAudioContext();
                audioContext.src = audioPath;

                audioContext.onCanplay(() => {
                    // 累加总时长
                    this.ttsDuration += audioContext.duration;
                });

                audioContext.onPlay(() => {
                    console.log('[TTS] 音频片段开始播放');
                });

                audioContext.onEnded(() => {
                    console.log('[TTS] 音频片段播放完成');

                    // 延迟销毁音频上下文，避免爆破音
                    setTimeout(() => {
                        audioContext.stop();  // 先停止
                        setTimeout(() => {
                            audioContext.destroy();  // 再销毁
                            resolve();
                        }, 50);  // 延迟50ms销毁
                    }, 100);  // 播放结束后等待100ms
                });

                audioContext.onError((err) => {
                    console.error('[TTS] 音频片段播放失败:', err);
                    audioContext.stop();
                    setTimeout(() => {
                        audioContext.destroy();
                        reject(err);
                    }, 50);
                });

                audioContext.play();
            });
        },

        /**
         * 停止 TTS 播放
         */
        stopTTS() {
            console.log('[TTS] 停止播放');

            // 设置停止标志（用于流式模式）
            this.ttsStopRequested = true;

            // 停止批量模式的音频
            if (this.ttsAudioContext) {
                this.ttsAudioContext.stop();
                this.ttsAudioContext.destroy();
                this.ttsAudioContext = null;
            }

            this.ttsPlaying = false;
        },

        /**
         * 保存临时音频文件
         */
        async saveTempAudioFile(arrayBuffer) {
            return new Promise((resolve, reject) => {
                const fs = uni.getFileSystemManager();
                const tempFilePath = `${wx.env.USER_DATA_PATH}/tts_${Date.now()}.mp3`;

                fs.writeFile({
                    filePath: tempFilePath,
                    data: arrayBuffer,
                    success: () => {
                        resolve(tempFilePath);
                    },
                    fail: (err) => {
                        reject(err);
                    }
                });
            });
        }
    }
};
</script>

<style scoped>
.message-bubble {
    width: 100%;
    padding: 10px 15px;
}

.bubble-container {
    display: flex;
    flex-direction: row;
    align-items: flex-start;
    max-width: 100%;
    box-sizing: border-box;
}

/* 用户消息 - 右侧 */
.user-bubble {
    margin-left: auto;
    flex-direction: row-reverse;
    max-width: 85%;
}

.user-bubble .bubble-content {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #ffffff;
    margin-right: 10px;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

/* AI 消息 - 左侧 */
.ai-bubble {
    margin-right: auto;
    max-width: 95%;
}

.ai-bubble .bubble-content {
    background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
    color: #333333;
    margin-left: 10px;
    border: 1px solid rgba(102, 126, 234, 0.1);
    box-shadow: 0 2px 12px rgba(102, 126, 234, 0.08);
    position: relative;
}

/* AI 气泡装饰 */
.ai-bubble .bubble-content::before {
    content: '';
    position: absolute;
    left: -1px;
    top: 0;
    width: 3px;
    height: 100%;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 16px 0 0 16px;
}

/* 头像 */
.bubble-avatar {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    flex-shrink: 0;
}

/* 用户头像 */
.user-avatar {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.user-avatar text {
    font-size: 24px;
    color: #ffffff;
}

/* 气泡内容 */
.bubble-content {
    padding: 12px 16px;
    border-radius: 16px;
    max-width: calc(100% - 50px);
    /* 减去头像宽度和间距 */
    word-wrap: break-word;
    word-break: break-word;
    position: relative;
    box-sizing: border-box;
}

.bubble-text {
    font-size: 15px;
    line-height: 1.6;
    white-space: pre-wrap;
    word-break: break-word;
}

/* Markdown 内容样式 */
.markdown-content {
    width: 100%;
    max-width: 100%;
    word-wrap: break-word;
    word-break: break-word;
    overflow-wrap: break-word;
    box-sizing: border-box;
}

/* rich-text 中的样式需要内联，已在 computed 中处理 */

/* 语音播放控件 */
.voice-player {
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px solid rgba(102, 126, 234, 0.1);
}

.voice-play-control {
    display: inline-flex;
    flex-direction: row;
    align-items: center;
    padding: 6px 12px;
    border-radius: 16px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    cursor: pointer;
    transition: all 0.3s ease;
}

.voice-play-control:active {
    transform: scale(0.95);
    opacity: 0.8;
}

.voice-play-control text {
    color: #ffffff;
    font-size: 14px;
}

.voice-play-text {
    margin-left: 6px;
    font-weight: 500;
}

.voice-duration-text {
    margin-left: 8px;
    font-size: 12px;
    color: rgba(255, 255, 255, 0.8);
    font-weight: 400;
}

/* 操作按钮 */
.bubble-actions {
    display: flex;
    flex-direction: row;
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px solid rgba(102, 126, 234, 0.1);
    gap: 12px;
}

.action-btn {
    display: inline-flex;
    flex-direction: row;
    align-items: center;
    transition: all 0.2s ease;
    padding: 4px 8px;
    border-radius: 4px;
    background: rgba(102, 126, 234, 0.1);
    cursor: pointer;
}

.action-btn:active {
    background: rgba(102, 126, 234, 0.2);
    transform: scale(0.95);
}

.action-btn:hover {
    background: rgba(102, 126, 234, 0.15);
}

.action-btn text {
    font-size: 12px;
    color: #667eea;
    font-weight: 500;
}

.action-text {
    margin-left: 4px;
}

/* 加载动画 */
.loading-indicator {
    display: flex;
    flex-direction: row;
    align-items: center;
    margin-left: 54px;
    margin-top: 8px;
    padding: 12px 16px;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
    border-radius: 16px;
    box-shadow: 0 2px 12px rgba(102, 126, 234, 0.08);
}

.loading-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    margin: 0 4px;
    animation: bounce 1.4s infinite ease-in-out both;
}

.loading-dot:nth-child(1) {
    animation-delay: -0.32s;
}

.loading-dot:nth-child(2) {
    animation-delay: -0.16s;
}

@keyframes bounce {

    0%,
    80%,
    100% {
        transform: scale(0);
        opacity: 0.5;
    }

    40% {
        transform: scale(1);
        opacity: 1;
    }
}

/* 语音消息样式 */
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
    transition: all 0.3s;
}

.voice-play-btn:active {
    transform: scale(0.9);
}

.voice-play-btn text {
    font-size: 20px;
    color: #fff;
}

.voice-text {
    font-size: 14px;
    color: #fff;
    flex: 1;
}

/* 用户语音消息样式 */
.voice-message-user {
    display: flex;
    flex-direction: column;
    gap: 8px;
    min-width: 150px;
}

.voice-header {
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 12px;
}

.voice-play-btn-user {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.3);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.3s;
    flex-shrink: 0;
}

.voice-play-btn-user:active {
    transform: scale(0.95);
    background: rgba(255, 255, 255, 0.4);
}

.voice-play-btn-user text {
    font-size: 20px;
    color: #ffffff;
}

.voice-duration {
    font-size: 14px;
    color: #ffffff;
    font-weight: 500;
}

.voice-text-wrapper {
    padding: 8px 0;
    border-top: 1px solid rgba(255, 255, 255, 0.2);
}

.voice-recognized-text {
    font-size: 13px;
    color: rgba(255, 255, 255, 0.9);
    line-height: 1.5;
    word-wrap: break-word;
    word-break: break-word;
    white-space: pre-wrap;
}

.voice-time {
    font-size: 11px;
    color: rgba(255, 255, 255, 0.7);
    align-self: flex-end;
}

/* 识别状态 */
.voice-recognizing {
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 8px;
    padding: 6px 0;
    border-top: 1px solid rgba(255, 255, 255, 0.2);
}

.recognizing-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.9);
    animation: pulse 1.5s infinite ease-in-out;
}

@keyframes pulse {
    0%, 100% {
        opacity: 1;
        transform: scale(1);
    }
    50% {
        opacity: 0.5;
        transform: scale(0.8);
    }
}

.recognizing-text {
    font-size: 12px;
    color: rgba(255, 255, 255, 0.9);
    font-weight: 500;
}

/* 禁用的播放按钮 */
.voice-play-btn-user.disabled {
    opacity: 0.5;
    cursor: not-allowed;
}
</style>
