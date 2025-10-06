<template>
    <scroll-view class="message-list" :scroll-y="true" :scroll-top="scrollTop" :scroll-with-animation="true"
        @scrolltoupper="onScrollToUpper">
        <!-- 欢迎消息 -->
        <view v-if="messages.length === 0" class="welcome-container">
            <view class="welcome-icon">
                <text class="cuIcon-robot"></text>
            </view>
            <view class="welcome-title">AI Gateway 智能助手</view>
            <view class="welcome-desc">我可以帮您回答问题、提供建议</view>

            <!-- 快捷问题 -->
            <view class="quick-questions">
                <view v-for="(question, index) in quickQuestions" :key="index" class="quick-question-item"
                    @tap="onQuickQuestion(question)">
                    <text>{{ question }}</text>
                </view>
            </view>
        </view>

        <!-- 消息列表 -->
        <view v-else class="messages-container">
            <MessageBubble v-for="(message, index) in messages" :key="message.id || index" :message="message"
                :role="message.role" :loading="message.role === 'ai' && index === messages.length - 1 && aiLoading"
                @copy="onCopy" @retry="onRetry" />
        </view>

        <!-- 底部占位 -->
        <view class="bottom-spacer"></view>
    </scroll-view>
</template>

<script>
import MessageBubble from './MessageBubble.vue';

export default {
    name: 'MessageList',
    components: {
        MessageBubble
    },
    props: {
        messages: {
            type: Array,
            default: () => []
        },
        aiLoading: {
            type: Boolean,
            default: false
        }
    },
    data() {
        return {
            scrollTop: 0,
            scrollTopOld: 0,
            quickQuestions: [
                '你能做什么？',
                '介绍一下你的功能',
                '如何使用这个对话系统？',
                '给我讲个笑话'
            ]
        };
    },
    watch: {
        messages: {
            handler() {
                this.$nextTick(() => {
                    this.scrollToBottom();
                });
            },
            deep: true
        }
    },
    methods: {
        scrollToBottom() {
            // 使用 scroll-top 滚动到底部，避免 scroll-into-view 的元素未渲染问题
            if (this.messages.length > 0) {
                this.$nextTick(() => {
                    setTimeout(() => {
                        // 设置一个很大的值，确保滚动到底部
                        // 每次需要改变值才能触发滚动，所以使用交替值
                        this.scrollTopOld = this.scrollTop;
                        this.scrollTop = this.scrollTopOld === 999999 ? 999998 : 999999;
                    }, 150);  // 适当延迟确保 DOM 完全渲染
                });
            }
        },
        onScrollToUpper() {
            // 下拉加载更多历史消息
            this.$emit('loadMore');
        },
        onCopy(message) {
            this.$emit('copy', message);
        },
        onRetry(message) {
            this.$emit('retry', message);
        },
        onQuickQuestion(question) {
            this.$emit('quickQuestion', question);
        }
    },
    mounted() {
        this.scrollToBottom();
    }
};
</script>

<style scoped>
.message-list {
    flex: 1;
    height: 100%;
    background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f1 100%);
}

/* 欢迎界面 */
.welcome-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 30px;
    min-height: 400px;
}

.welcome-icon {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 20px;
    box-shadow: 0 8px 24px rgba(102, 126, 234, 0.3);
}

.welcome-icon text {
    font-size: 40px;
    color: #ffffff;
}

.welcome-title {
    font-size: 24px;
    font-weight: bold;
    color: #333333;
    margin-bottom: 10px;
}

.welcome-desc {
    font-size: 14px;
    color: #666666;
    margin-bottom: 30px;
}

/* 快捷问题 */
.quick-questions {
    width: 100%;
    max-width: 600px;
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.quick-question-item {
    background: #ffffff;
    padding: 15px 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    cursor: pointer;
    transition: all 0.3s;
}

.quick-question-item:active {
    transform: scale(0.98);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
}

.quick-question-item text {
    font-size: 14px;
    color: #667eea;
}

/* 消息容器 */
.messages-container {
    padding: 10px 0;
}

/* 底部占位 */
.bottom-spacer {
    height: 20px;
}
</style>
