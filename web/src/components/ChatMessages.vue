<template>
  <div class="chat-messages" ref="scrollContainer" @scroll="onScroll">
    <!-- 空状态：摄像头关闭时显示欢迎页 -->
    <div v-if="messages.length === 0 && !cameraActive" class="empty-state">
      <div class="empty-icon-wrapper">
        <AppIcon name="chat" :size="64" class="empty-icon" />
      </div>
      <h2 class="empty-title">Vision Chat AI</h2>
      <p class="empty-desc">
        点击 <AppIcon name="camera" :size="16" class="empty-inline-icon" /> 打开摄像头，让 AI 看到你的世界<br />
        输入消息或点击 <AppIcon name="mic" :size="16" class="empty-inline-icon" /> 开始语音对话
      </p>
    </div>

    <!-- 消息列表 -->
    <template v-else>
      <ChatMessage
        v-for="msg in messages"
        :key="msg.id"
        :message="msg"
      />
    </template>

    <!-- 滚动到底部 FAB -->
    <transition name="fab-fade">
      <button
        v-if="showScrollBtn"
        class="scroll-btn"
        @click="scrollToBottom"
        title="回到底部"
      >
        ↓
      </button>
    </transition>
  </div>
</template>

<script>
import ChatMessage from './ChatMessage.vue'
import AppIcon from './AppIcon.vue'

export default {
  name: 'ChatMessages',
  components: { ChatMessage, AppIcon },
  props: {
    messages: { type: Array, required: true },
    cameraActive: { type: Boolean, default: false },
  },
  data() {
    return {
      showScrollBtn: false,
      autoScrollEnabled: true,
    }
  },
  watch: {
    messages: {
      handler() {
        if (this.autoScrollEnabled) {
          this.$nextTick(() => this.scrollToBottom())
        }
      },
      deep: true,
    },
  },
  methods: {
    onScroll() {
      const el = this.$refs.scrollContainer
      if (!el) return
      const threshold = 80
      const distToBottom = el.scrollHeight - el.scrollTop - el.clientHeight
      this.autoScrollEnabled = distToBottom < threshold
      this.showScrollBtn = !this.autoScrollEnabled && this.messages.length > 0
    },
    scrollToBottom() {
      const el = this.$refs.scrollContainer
      if (!el) return
      el.scrollTop = el.scrollHeight
      this.showScrollBtn = false
      this.autoScrollEnabled = true
    },
  },
}
</script>

<style scoped>
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-6);
  scroll-behavior: smooth;
}

/* ---- 空状态 ---- */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-align: center;
  padding: var(--space-8);
  animation: empty-fade-in 0.6s ease both;
}

@keyframes empty-fade-in {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

.empty-icon-wrapper {
  width: 128px;
  height: 128px;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(74,108,247,0.2), rgba(107,92,231,0.1));
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: var(--space-8);
  color: var(--accent-primary);
  box-shadow: 0 0 60px rgba(74,108,247,0.15);
}

.empty-title {
  font-size: 32px;
  font-weight: var(--font-weight-bold);
  background: linear-gradient(135deg, var(--text-primary) 0%, var(--accent-primary) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: var(--space-4);
  letter-spacing: -0.5px;
}

.empty-desc {
  font-size: 16px;
  color: var(--text-tertiary);
  line-height: 1.8;
  max-width: 380px;
}

.empty-inline-icon {
  vertical-align: -3px;
  color: var(--accent-primary);
}

/* ---- 滚动按钮 ---- */
.scroll-btn {
  position: sticky;
  bottom: var(--space-4);
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-full);
  background: var(--bg-elevated);
  border: 1px solid var(--border-primary);
  color: var(--text-secondary);
  cursor: pointer;
  font-size: var(--font-size-lg);
  box-shadow: var(--shadow-md);
  transition: all 150ms ease;
  z-index: var(--z-panel);
}

.scroll-btn:hover {
  background: var(--accent-primary);
  color: #fff;
  border-color: var(--accent-primary);
}

.fab-fade-enter-active,
.fab-fade-leave-active {
  transition: opacity 200ms ease, transform 200ms ease;
}

.fab-fade-enter,
.fab-fade-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(8px);
}
</style>
