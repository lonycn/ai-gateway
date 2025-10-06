<template>
	<view class="ai-avatar-container">
		<!-- AI 机器人头像 -->
		<image
			class="ai-avatar-image"
			src="/static/ai-avatar.svg"
			mode="aspectFit"
		/>
	</view>
</template>

<script>
export default {
	name: 'AiAvatar'
};
</script>

<style scoped>
.ai-avatar-container {
	width: 44px;
	height: 44px;
	border-radius: 50%;
	background: #ffffff;
	box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
	display: flex;
	align-items: center;
	justify-content: center;
	flex-shrink: 0;
	overflow: hidden;
}

.ai-avatar-image {
	width: 100%;
	height: 100%;
}
</style>
