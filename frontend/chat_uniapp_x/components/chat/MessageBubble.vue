<template>
	<view class="message-bubble" :class="'message-' + role">
		<!-- 用户消息 -->
		<view v-if="role === 'user'" class="bubble-container user-bubble">
			<view class="bubble-avatar">
				<text class="cuIcon-people"></text>
			</view>
			<view class="bubble-content">
				<!-- 语音消息 -->
				<view v-if="message.type === 'voice' && message.audioUrl" class="voice-message-user">
					<view class="voice-header">
						<view class="voice-play-btn-user" @tap="playVoice">
							<text v-if="!playing" class="cuIcon-voice"></text>
							<text v-else class="cuIcon-loading2 cuIconfont-spin"></text>
						</view>
						<text class="voice-duration">{{ formatDuration(message.duration) }}</text>
					</view>
					<view class="voice-text-wrapper" v-if="message.content">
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
			<view class="bubble-avatar">
				<text class="cuIcon-robot"></text>
			</view>
			<view class="bubble-content">
				<!-- Markdown 渲染 -->
				<rich-text class="bubble-text markdown-content" :nodes="renderedContent"></rich-text>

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
export default {
	name: 'MessageBubble',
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
			audioContext: null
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

			// 代码块 ```code```
			html = html.replace(/```([\s\S]*?)```/g, '<pre style="background:#f5f5f5;padding:8px;border-radius:4px;overflow-x:auto;margin:8px 0;"><code>$1</code></pre>');

			// 行内代码 `code`
			html = html.replace(/`([^`]+)`/g, '<code style="background:#f5f5f5;padding:2px 6px;border-radius:3px;font-family:monospace;font-size:90%;">$1</code>');

			// 粗体 **text** 或 __text__
			html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
			html = html.replace(/__([^_]+)__/g, '<strong>$1</strong>');

			// 斜体 *text* 或 _text_
			html = html.replace(/\*([^*]+)\*/g, '<em>$1</em>');
			html = html.replace(/_([^_]+)_/g, '<em>$1</em>');

			// 链接 [text](url)
			html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" style="color:#667eea;text-decoration:underline;">$1</a>');

			// 换行符转换为 <br>
			html = html.replace(/\n/g, '<br>');

			return html;
		}
	},
	beforeUnmount() {
		// 组件销毁时停止播放
		this.stopAudio();
	},
	methods: {
		/**
		 * 播放/停止语音
		 */
		playVoice() {
			if (!this.message.audioUrl) {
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
				this.startAudio();
			}
		},

		/**
		 * 开始播放音频
		 */
		startAudio() {
			try {
				this.audioContext = uni.createInnerAudioContext();
				this.audioContext.src = this.message.audioUrl;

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
		 * 格式化时间
		 */
		formatTime(timestamp) {
			if (!timestamp) return '';
			const date = new Date(timestamp);
			const hours = String(date.getHours()).padStart(2, '0');
			const minutes = String(date.getMinutes()).padStart(2, '0');
			return `${hours}:${minutes}`;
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
	max-width: 85%;
	box-sizing: border-box;
}

/* 用户消息 - 右侧 */
.user-bubble {
	margin-left: auto;
	flex-direction: row-reverse;
}

.user-bubble .bubble-content {
	background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
	color: #ffffff;
	margin-right: 10px;
}

/* AI 消息 - 左侧 */
.ai-bubble {
	margin-right: auto;
}

.ai-bubble .bubble-content {
	background: #f0f0f0;
	color: #333333;
	margin-left: 10px;
}

/* 头像 */
.bubble-avatar {
	width: 40px;
	height: 40px;
	border-radius: 50%;
	background: #ffffff;
	display: flex;
	align-items: center;
	justify-content: center;
	box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
	flex-shrink: 0;
}

.bubble-avatar text {
	font-size: 24px;
	color: #667eea;
}

/* 气泡内容 */
.bubble-content {
	padding: 12px 16px;
	border-radius: 16px;
	max-width: calc(100% - 50px); /* 减去头像宽度和间距 */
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

/* 操作按钮 */
.bubble-actions {
	display: flex;
	flex-direction: row;
	margin-top: 8px;
	gap: 12px;
}

.action-btn {
	display: inline-flex;
	flex-direction: row;
	align-items: center;
	padding: 4px 8px;
	border-radius: 4px;
	background: rgba(102, 126, 234, 0.1);
	cursor: pointer;
}

.action-btn:active {
	background: rgba(102, 126, 234, 0.2);
}

.action-btn text {
	font-size: 12px;
	color: #667eea;
}

.action-text {
	margin-left: 4px;
}

/* 加载动画 */
.loading-indicator {
	display: flex;
	flex-direction: row;
	align-items: center;
	margin-left: 50px;
	margin-top: 5px;
}

.loading-dot {
	width: 8px;
	height: 8px;
	border-radius: 50%;
	background: #667eea;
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
	0%, 80%, 100% {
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
</style>
