<template>
    <view class="voice-button-container">
        <!-- 长按录音按钮 - 微信样式 -->
        <view :class="['voice-button', { 'voice-button--active': recording }]" @touchstart="onTouchStart"
            @touchmove="onTouchMove" @touchend="onTouchEnd" @touchcancel="onTouchCancel">
            <text class="voice-button-text">{{ buttonText }}</text>
        </view>

        <!-- 录音蒙层 - 微信样式 -->
        <view v-if="showMask" class="voice-mask">
            <!-- 上方取消区域 -->
            <view :class="['cancel-area', { 'cancel-area--active': isCanceling }]">
                <text class="cancel-area-text">{{ isCanceling ? '松开手指，取消发送' : ' ' }}</text>
            </view>

            <!-- 中央录音区域 -->
            <view class="recording-area">
                <!-- 麦克风图标 / 取消图标 -->
                <view :class="['icon-wrapper', { 'icon-wrapper--cancel': isCanceling }]">
                    <view v-if="!isCanceling" class="mic-icon">
                        <text class="cuIcon-voice"></text>
                        <!-- 声波动画 -->
                        <view class="sound-waves">
                            <view v-for="i in 3" :key="i"
                                :class="['sound-wave', { 'sound-wave--active': recording && isSpeaking }]"
                                :style="{ animationDelay: (i * 0.15) + 's' }"></view>
                        </view>
                    </view>
                    <view v-else class="cancel-icon-wrapper">
                        <text class="cuIcon-close cancel-icon"></text>
                    </view>
                </view>

                <!-- 实时识别文本（已禁用实时 ASR WebSocket） -->
                <!-- <view v-if="enableRealtime && recognizedText && !isCanceling" class="recognized-text-box">
					<text class="recognized-text">{{ recognizedText }}</text>
				</view> -->

                <!-- 录音时长 -->
                <text v-if="!isCanceling" class="duration-text">
                    {{ formatRecordingDuration(recordingDuration) }}
                </text>

                <!-- 提示文字 -->
                <text :class="['recording-text', { 'recording-text--cancel': isCanceling }]">
                    {{ isCanceling ? '松开手指，取消发送' : '手指上滑，取消发送' }}
                </text>

                <!-- 倒计时 -->
                <text v-if="countdownValue > 0 && countdownValue <= 10 && !isCanceling" class="countdown-text">
                    {{ countdownValue }}s
                </text>
            </view>
        </view>

        <!-- 录音时长不足提示 -->
        <view v-if="showLackTips" class="voice-tips">
            <text>说话时间太短</text>
        </view>
    </view>
</template>

<script>
import { useRecorderManager } from './hooks/useRecorderManager.ts';

export default {
    name: 'VoiceButton',
    props: {
        // 是否禁用
        disabled: {
            type: Boolean,
            default: false
        },
        // 最小录音时长（毫秒）
        minDuration: {
            type: Number,
            default: 1000
        },
        // 最大录音时长（毫秒）
        maxDuration: {
            type: Number,
            default: 60000
        },
        // 是否启用实时识别
        enableRealtime: {
            type: Boolean,
            default: true
        },
        // WebSocket 基础 URL
        wsBaseUrl: {
            type: String,
            default: ''
        }
    },
    data() {
        return {
            recording: false,
            showMask: false,
            showLackTips: false,
            isSpeaking: false,
            isCanceling: false,
            countdownValue: 0,
            audioPath: '',
            touchStartTime: 0,
            touchStartY: 0,
            currentY: 0,
            recorderManager: null,
            longPressTimer: null,
            permissionChecked: false,
            hasPermission: false,
            recordingDuration: 0,  // 录音时长（秒）
            durationTimer: null,   // 时长计时器
            // 实时识别相关
            asrSocket: null,       // ASR WebSocket 连接
            recognizedText: '',    // 实时识别文本
            asrConnected: false    // ASR 连接状态
        };
    },
    computed: {
        buttonText() {
            if (this.disabled) return '不可用';
            if (this.isCanceling) return '松开取消';
            if (this.recording) return '松开发送';
            return '按住说话';
        },
        maskText() {
            if (this.isCanceling) {
                return '松开手指，取消发送';
            }
            if (this.recording) {
                return this.isSpeaking ? '正在录音...' : '请说话...';
            }
            return '准备录音...';
        }
    },
    mounted() {
        console.log('[VoiceButton] mounted - 开始初始化');
        this.initRecorder();
        this.checkPermission();
        console.log('[VoiceButton] mounted - 初始化完成, recorderRefs:', !!this.recorderRefs);
        // 不在 mounted 时连接 ASR，改为录音时才连接
    },
    beforeUnmount() {
        this.disconnectASR();
        this.stopDurationTimer();
    },
    watch: {
        // wsBaseUrl变化时不主动连接ASR，改为录音时按需连接
        wsBaseUrl(newVal, oldVal) {
            console.log('[VoiceButton] wsBaseUrl changed from', oldVal, 'to', newVal);
        }
    },
    methods: {
        /**
         * 初始化录音管理器
         */
        initRecorder() {
            const {
                recording: recordingRef,
                isSpeaking: isSpeakingRef,
                countdownValue: countdownRef,
                audioPath: audioPathRef,
                recordingCancel: recordingCancelRef,
                isLack,
                start,
                stop
            } = useRecorderManager(
                {
                    modelValue: false,
                    duration: this.maxDuration,
                    minDuration: this.minDuration,
                    format: 'mp3',
                    sampleRate: 16000,
                    numberOfChannels: 1,
                    encodeBitRate: 48000, // 小程序要求：24000-96000
                    analysisVolumn: true,
                    countdown: true,
                    detectDecibel: true
                },
                {
                    onError: (err) => {
                        console.error('录音错误:', err);
                        this.$emit('error', err);
                        this.stopASR();
                        this.resetRecording();
                    },
                    onStart: () => {
                        console.log('录音开始');
                        this.recording = true;
                        this.showMask = true;
                        this.startDurationTimer();
                        // 禁用实时 ASR WebSocket（避免超出微信小程序 2 个 WebSocket 限制）
                        // 改为录音结束后通过 HTTP API 识别
                    },
                    onStop: (tempFilePath, res) => {
                        console.log('录音结束:', tempFilePath);
                        this.stopDurationTimer();
                        // 录音结束后，直接发送录音文件进行识别
                        // 不使用实时 ASR WebSocket（避免超出微信小程序连接限制）
                        if (tempFilePath && !this.isCanceling) {
                            this.$emit("record", { audioPath: tempFilePath, duration: res?.duration || 0 });
                        }
                        this.resetRecording();
                    },
                    onLack: () => {
                        console.log('录音时长不足');
                        this.showLackTips = true;
                        setTimeout(() => {
                            this.showLackTips = false;
                        }, 2000);
                    },
                    onFrameRecorded: (res) => {
                        // 实时音频帧处理（当前禁用 ASR WebSocket）
                        // 微信小程序限制最多 2 个 WebSocket 连接
                        // 已有聊天 WebSocket，不再创建 ASR WebSocket
                    }
                }
            );

            // 保存 refs 和方法
            this.recorderRefs = {
                recording: recordingRef,
                isSpeaking: isSpeakingRef,
                countdownValue: countdownRef,
                audioPath: audioPathRef,
                recordingCancel: recordingCancelRef,
                isLack,
                start,
                stop
            };

            // 监听状态变化
            this.$watch(() => recordingRef.value, (val) => {
                this.recording = val;
            });

            this.$watch(() => isSpeakingRef.value, (val) => {
                this.isSpeaking = val;
            });

            this.$watch(() => countdownRef.value, (val) => {
                this.countdownValue = val;
            });

            this.$watch(() => audioPathRef.value, (val) => {
                this.audioPath = val;
            });
        },

        /**
         * 检查录音权限（组件加载时执行一次）
         */
        async checkPermission() {
            try {
                const settingRes = await uni.getSetting();

                if (settingRes.authSetting['scope.record'] === false) {
                    this.hasPermission = false;
                    this.permissionChecked = true;
                } else if (settingRes.authSetting['scope.record'] === undefined) {
                    // 未询问过，等待用户首次触发时请求
                    this.hasPermission = false;
                    this.permissionChecked = false;
                } else {
                    // 已授权
                    this.hasPermission = true;
                    this.permissionChecked = true;
                }
            } catch (error) {
                console.error('检查录音权限失败:', error);
                this.hasPermission = false;
                this.permissionChecked = true;
            }
        },

        /**
         * 按下开始录音
         */
        async onTouchStart(e) {
            if (this.disabled || this.recording) return;

            e.preventDefault();
            this.touchStartTime = Date.now();
            this.touchStartY = e.touches[0].clientY;
            this.currentY = this.touchStartY;
            this.isCanceling = false;

            // 减少长按检测时间到100ms
            this.longPressTimer = setTimeout(async () => {
                // 检查录音器是否初始化
                if (!this.recorderRefs || !this.recorderRefs.start) {
                    console.error('[VoiceButton] 录音器未初始化');
                    uni.showToast({
                        title: '录音器初始化失败',
                        icon: 'none'
                    });
                    return;
                }

                // 如果还没检查过权限，先请求权限
                if (!this.permissionChecked) {
                    try {
                        const authResult = await uni.authorize({
                            scope: 'scope.record'
                        });

                        if (authResult.errMsg === 'authorize:ok') {
                            this.hasPermission = true;
                            this.permissionChecked = true;
                            this.recorderRefs.start();
                        }
                    } catch (error) {
                        console.error('[VoiceButton] 录音权限请求错误:', error);
                        uni.showToast({
                            title: '需要录音权限',
                            icon: 'none'
                        });
                        this.hasPermission = false;
                        this.permissionChecked = true;
                    }
                } else if (!this.hasPermission) {
                    // 用户已拒绝，引导去设置
                    uni.showModal({
                        title: '需要录音权限',
                        content: '请在系统设置中开启录音权限',
                        confirmText: '去设置',
                        cancelText: '取消',
                        success: (res) => {
                            if (res.confirm) {
                                uni.openSetting({
                                    success: (settingRes) => {
                                        if (settingRes.authSetting['scope.record']) {
                                            this.hasPermission = true;
                                        }
                                    }
                                });
                            }
                        }
                    });
                } else {
                    // 已授权，直接开始录音
                    console.log('[VoiceButton] 开始录音, recorderRefs:', !!this.recorderRefs, 'start:', !!this.recorderRefs.start);
                    this.recorderRefs.start();
                }
            }, 100); // 减少到100ms，更快响应
        },

        /**
         * 滑动检测（上滑取消）
         */
        onTouchMove(e) {
            if (!this.recording) return;

            e.preventDefault();
            this.currentY = e.touches[0].clientY;

            // 计算滑动距离（向上滑动为负值）
            const deltaY = this.currentY - this.touchStartY;

            // 向上滑动超过80px时进入取消状态
            if (deltaY < -80) {
                this.isCanceling = true;
            } else {
                this.isCanceling = false;
            }
        },

        /**
         * 松开结束录音
         */
        onTouchEnd(e) {
            e.preventDefault();

            // 清除长按定时器
            if (this.longPressTimer) {
                clearTimeout(this.longPressTimer);
                this.longPressTimer = null;
            }

            // 如果没有在录音，说明是短按，直接返回
            if (!this.recording) {
                this.isCanceling = false;
                return;
            }

            if (this.disabled) return;

            // 如果处于取消状态，取消录音
            if (this.isCanceling) {
                console.log('用户取消录音');
                // 设置取消标志，防止onStop触发emit
                this.recorderRefs.recordingCancel.value = true;
                this.recorderRefs.stop();
                this.resetRecording();
                uni.showToast({
                    title: '已取消',
                    icon: 'none',
                    duration: 1000
                });
                return;
            }

            const duration = Date.now() - this.touchStartTime;

            // 检查是否达到最小时长
            if (duration < this.minDuration) {
                console.log('录音时长不足，取消录音');
                this.showLackTips = true;
                setTimeout(() => {
                    this.showLackTips = false;
                }, 2000);
            }

            // 停止录音
            this.recorderRefs.stop();
        },

        /**
         * 取消录音
         */
        onTouchCancel(e) {
            e.preventDefault();

            // 清除长按定时器
            if (this.longPressTimer) {
                clearTimeout(this.longPressTimer);
                this.longPressTimer = null;
            }

            if (this.disabled || !this.recording) return;

            console.log('录音取消');

            // 停止录音
            this.recorderRefs.stop();
            this.resetRecording();
        },

        /**
         * 格式化录音时长
         */
        formatRecordingDuration(seconds) {
            if (seconds < 60) {
                return `${seconds}"`;
            } else {
                const mins = Math.floor(seconds / 60);
                const secs = seconds % 60;
                return `${mins}'${secs.toString().padStart(2, '0')}"`;
            }
        },

        /**
         * 启动时长计时器
         */
        startDurationTimer() {
            this.recordingDuration = 0;
            this.durationTimer = setInterval(() => {
                this.recordingDuration++;
            }, 1000);
        },

        /**
         * 停止时长计时器
         */
        stopDurationTimer() {
            if (this.durationTimer) {
                clearInterval(this.durationTimer);
                this.durationTimer = null;
            }
        },

        /**
         * 重置录音状态
         */
        resetRecording() {
            this.recording = false;
            this.showMask = false;
            this.isSpeaking = false;
            this.isCanceling = false;
            this.countdownValue = 0;
            this.touchStartTime = 0;
            this.touchStartY = 0;
            this.currentY = 0;
            this.recordingDuration = 0;
            this.recognizedText = '';
            this.stopDurationTimer();
        },

        /**
         * 连接 ASR WebSocket
         */
        connectASR() {
            return new Promise((resolve, reject) => {
                if (!this.enableRealtime || !this.wsBaseUrl) {
                    console.log('[VoiceButton] 实时识别未启用或未配置 WebSocket URL, enableRealtime:', this.enableRealtime, 'wsBaseUrl:', this.wsBaseUrl);
                    reject('ASR配置错误');
                    return;
                }

                // 如果已经连接，直接返回
                if (this.asrConnected) {
                    console.log('[VoiceButton] ASR 已连接，跳过重复连接');
                    resolve();
                    return;
                }

                const wsUrl = `${this.wsBaseUrl}/api/ws/asr?format=mp3&sampleRate=16000&language=zh`;
                console.log('[VoiceButton] 开始连接 ASR WebSocket:', wsUrl);

                this.asrSocket = uni.connectSocket({
                    url: wsUrl,
                    success: () => {
                        console.log('[VoiceButton] ASR WebSocket 连接请求已发送');
                    },
                    fail: (err) => {
                        console.error('[VoiceButton] ASR WebSocket 连接失败:', err);
                        reject(err);
                    }
                });

                // 监听连接打开
                this.asrSocket.onOpen(() => {
                    console.log('[VoiceButton] ✅ ASR WebSocket 已连接');
                    this.asrConnected = true;
                    resolve();
                });

                // 监听消息
                this.asrSocket.onMessage((res) => {
                    try {
                        const data = JSON.parse(res.data);
                        console.log('[VoiceButton] ASR 消息:', data.type);

                        if (data.type === 'connected') {
                            console.log('[VoiceButton] ASR 连接确认:', data.message);
                        } else if (data.type === 'asr_result') {
                            // 实时识别结果
                            this.recognizedText = data.full_text || '';
                            console.log('[VoiceButton] 📝 识别文本:', this.recognizedText);
                        }
                    } catch (error) {
                        console.error('[VoiceButton] 解析 ASR 消息失败:', error);
                    }
                });

                // 监听连接关闭
                this.asrSocket.onClose(() => {
                    console.log('[VoiceButton] ASR WebSocket 已断开');
                    this.asrConnected = false;
                });

                // 监听错误
                this.asrSocket.onError((err) => {
                    console.error('[VoiceButton] ❌ ASR WebSocket 错误:', err);
                    this.asrConnected = false;
                    reject(err);
                });
            });
        },

        /**
         * 断开 ASR WebSocket
         */
        disconnectASR() {
            if (this.asrSocket) {
                this.asrSocket.close();
                this.asrSocket = null;
                this.asrConnected = false;
            }
        },

        /**
         * 开始 ASR 识别（已禁用，避免 WebSocket 连接数超限）
         */
        async startASR() {
            console.log('[VoiceButton] ASR 实时识别已禁用（避免超出微信小程序 2 个 WebSocket 限制）');
            // 不再启动 ASR WebSocket，录音结束后通过 HTTP API 识别
            return;
        },

        /**
         * 停止 ASR 识别（已禁用）
         */
        stopASR() {
            // ASR WebSocket 已禁用，无需操作
            return;
        },

        /**
         * 发送音频帧到 ASR（已禁用）
         */
        sendAudioFrame(frameBuffer) {
            // ASR WebSocket 已禁用，不发送音频帧
            return;
        }
    }
};
</script>

<style scoped>
/* 微信样式 - 按住说话按钮 */
.voice-button-container {
    position: relative;
    width: 100%;
}

.voice-button {
    width: 100%;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #f5f5f5;
    border-radius: 6px;
    user-select: none;
    transition: background 0.2s;
}

.voice-button--active {
    background: #d0d0d0;
}

.voice-button-text {
    font-size: 15px;
    color: #000000;
    font-weight: 400;
}

/* 录音蒙层 - 微信样式 */
.voice-mask {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 9999;
    background: rgba(0, 0, 0, 0.6);
    display: flex;
    flex-direction: column;
    align-items: center;
}

/* 上方取消区域 */
.cancel-area {
    width: 100%;
    height: 150px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: transparent;
    transition: background 0.3s;
}

.cancel-area--active {
    background: rgba(255, 77, 79, 0.15);
}

.cancel-area-text {
    font-size: 16px;
    color: #ffffff;
    font-weight: 500;
}

/* 中央录音区域 */
.recording-area {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding-bottom: 150px;
}

/* 图标容器 */
.icon-wrapper {
    width: 160px;
    height: 160px;
    border-radius: 16px;
    background: rgba(255, 255, 255, 0.95);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 30px;
    position: relative;
    transition: background 0.3s;
}

.icon-wrapper--cancel {
    background: rgba(255, 240, 240, 0.95);
}

/* 麦克风图标 */
.mic-icon {
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
}

.mic-icon text {
    font-size: 64px;
    color: #07c160;
}

/* 声波动画 */
.sound-waves {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    margin-top: 16px;
    height: 30px;
}

.sound-wave {
    width: 3px;
    height: 10px;
    background: #07c160;
    border-radius: 2px;
    opacity: 0.3;
}

.sound-wave--active {
    animation: wave 0.8s ease-in-out infinite;
}

@keyframes wave {

    0%,
    100% {
        height: 10px;
        opacity: 0.3;
    }

    50% {
        height: 30px;
        opacity: 1;
    }
}

/* 取消图标 */
.cancel-icon-wrapper {
    display: flex;
    align-items: center;
    justify-content: center;
}

.cancel-icon {
    font-size: 64px;
    color: #ff4d4f;
}

/* 实时识别文本框 */
.recognized-text-box {
    max-width: 80%;
    max-height: 200px;
    background: rgba(255, 255, 255, 0.95);
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 20px;
    overflow-y: auto;
}

.recognized-text {
    font-size: 16px;
    color: #333333;
    line-height: 1.6;
    word-break: break-word;
}

/* 录音时长 */
.duration-text {
    font-size: 28px;
    color: #ffffff;
    font-weight: 600;
    margin-bottom: 20px;
    letter-spacing: 1px;
}

/* 提示文字 */
.recording-text {
    font-size: 15px;
    color: #ffffff;
    text-align: center;
    margin-bottom: 12px;
    transition: color 0.3s;
}

.recording-text--cancel {
    color: #ff4d4f;
}

/* 倒计时文字 */
.countdown-text {
    font-size: 13px;
    color: #ff6b6b;
    font-weight: 500;
}

/* 提示信息 */
.voice-tips {
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    z-index: 10000;
    background: rgba(0, 0, 0, 0.75);
    padding: 14px 20px;
    border-radius: 6px;
}

.voice-tips text {
    font-size: 15px;
    color: #ffffff;
}
</style>
