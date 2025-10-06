<template>
	<view class="chat-input-container">
		<view class="input-wrapper">
			<!-- 切换按钮：文字 <-> 语音（移到左侧，防止误触） -->
			<view class="switch-button" @tap="toggleInputMode">
				<text v-if="isVoiceMode" class="cuIcon-edit"></text>
				<text v-else class="cuIcon-voice"></text>
			</view>

			<!-- 文字输入模式 -->
			<view v-if="!isVoiceMode" class="text-input-wrapper">
				<textarea
					class="input-textarea"
					v-model="inputText"
					:placeholder="placeholder"
					:disabled="disabled"
					:auto-height="true"
					:maxlength="maxlength"
					@confirm="onSend"
					@input="onInput"
				/>

				<!-- 发送按钮 -->
				<view
					:class="['send-button',{ 'send-button-active': canSend }]"
					@tap="onSend"
				>
					<text class="cuIcon-send" v-if="!sending"></text>
					<text class="cuIcon-loading" v-else></text>
				</view>
			</view>

			<!-- 语音输入模式 -->
			<view v-else class="voice-input-wrapper">
				<VoiceButton
					:disabled="disabled || sending"
					:enableRealtime="true"
					:wsBaseUrl="wsBaseUrl"
					@record="onVoiceRecord"
					@realtimeText="onRealtimeText"
					@error="onVoiceError"
				/>
			</view>
		</view>

		<!-- 底部工具栏（可选） -->
		<view class="toolbar" v-if="showToolbar">
			<view class="toolbar-item" @tap="onVoice">
				<text class="cuIcon-voice"></text>
				<text class="toolbar-text">语音</text>
			</view>
			<view class="toolbar-item" @tap="onImage">
				<text class="cuIcon-pic"></text>
				<text class="toolbar-text">图片</text>
			</view>
		</view>
	</view>
</template>

<script>
import VoiceButton from '@/components/voice/VoiceButton.vue';

export default {
	name: 'ChatInput',
	components: {
		VoiceButton
	},
	props: {
		placeholder: {
			type: String,
			default: '输入消息...'
		},
		disabled: {
			type: Boolean,
			default: false
		},
		sending: {
			type: Boolean,
			default: false
		},
		maxlength: {
			type: Number,
			default: 1000
		},
		showToolbar: {
			type: Boolean,
			default: false
		},
		wsBaseUrl: {
			type: String,
			default: ''
		}
	},
	data() {
		return {
			inputText: '',
			isVoiceMode: false
		};
	},
	computed: {
		canSend() {
			return this.inputText.trim().length > 0 && !this.disabled && !this.sending;
		}
	},
	methods: {
		/**
		 * 切换输入模式（文字/语音）
		 */
		toggleInputMode() {
			this.isVoiceMode = !this.isVoiceMode;
		},

		/**
		 * 文字输入事件
		 */
		onInput(e) {
			this.inputText = e.detail.value;
			this.$emit('input', this.inputText);
		},

		/**
		 * 发送文字消息
		 */
		onSend() {
			if (!this.canSend) {
				return;
			}

			const text = this.inputText.trim();
			if (text) {
				this.$emit('send', text);
				this.inputText = '';
			}
		},

		/**
		 * 语音录制完成
		 */
		onVoiceRecord(recordData) {
			console.log('语音录制完成:', recordData);
			this.$emit('voice-record', recordData);
		},

		/**
		 * 实时识别文本
		 */
		onRealtimeText(data) {
			console.log('实时识别文本:', data);
			this.$emit('realtime-text', data);
		},

		/**
		 * 语音录制错误
		 */
		onVoiceError(error) {
			console.error('语音录制错误:', error);
			this.$emit('voice-error', error);
		},

		/**
		 * 工具栏-语音
		 */
		onVoice() {
			this.$emit('voice');
		},

		/**
		 * 工具栏-图片
		 */
		onImage() {
			this.$emit('image');
		},

		/**
		 * 清空输入
		 */
		clear() {
			this.inputText = '';
		},

		/**
		 * 设置文字
		 */
		setText(text) {
			this.inputText = text;
		}
	}
};
</script>

<style scoped>
.chat-input-container {
	background: #ffffff;
	border-top: 1px solid #e0e0e0;
	padding: 10px 15px;
	padding-bottom: calc(10px + env(safe-area-inset-bottom));
}

.input-wrapper {
	display: flex;
	flex-direction: row;
	align-items: flex-end;
	background: #f5f5f5;
	border-radius: 24px;
	padding: 8px 12px;
	min-height: 40px;
	gap: 8px;
}

/* 切换按钮 */
.switch-button {
	width: 36px;
	height: 36px;
	border-radius: 50%;
	background: #fff;
	display: flex;
	align-items: center;
	justify-content: center;
	flex-shrink: 0;
	cursor: pointer;
	transition: all 0.3s;
	box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.switch-button:active {
	transform: scale(0.9);
}

.switch-button text {
	font-size: 20px;
	color: #667eea;
}

/* 文字输入区域 */
.text-input-wrapper {
	flex: 1;
	display: flex;
	flex-direction: row;
	align-items: flex-end;
	gap: 8px;
}

.input-textarea {
	flex: 1;
	font-size: 15px;
	line-height: 1.5;
	max-height: 120px;
	min-height: 24px;
	background: transparent;
	border: none;
	outline: none;
}

.send-button {
	width: 36px;
	height: 36px;
	border-radius: 50%;
	background: #cccccc;
	display: flex;
	align-items: center;
	justify-content: center;
	flex-shrink: 0;
	transition: all 0.3s;
}

.send-button text {
	font-size: 18px;
	color: #ffffff;
}

.send-button-active {
	background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
	cursor: pointer;
}

.send-button-active:active {
	transform: scale(0.95);
}

/* 语音输入区域 */
.voice-input-wrapper {
	flex: 1;
	display: flex;
	align-items: center;
	justify-content: center;
}

/* 工具栏 */
.toolbar {
	display: flex;
	flex-direction: row;
	margin-top: 10px;
	gap: 20px;
}

.toolbar-item {
	display: flex;
	flex-direction: column;
	align-items: center;
	cursor: pointer;
}

.toolbar-item text {
	font-size: 24px;
	color: #667eea;
}

.toolbar-text {
	font-size: 12px !important;
	color: #999999 !important;
	margin-top: 4px;
}
</style>
