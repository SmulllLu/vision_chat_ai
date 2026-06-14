<template>
  <div
    class="chat-message"
    :class="[
      `chat-message--${message.role}`,
      { 'chat-message--streaming': message.isStreaming }
    ]"
  >
    <!-- 头像：assistant 在左，user 在右 -->
    <div class="message-avatar" :class="`message-avatar--${message.role}`">
      <AppIcon :name="message.role === 'assistant' ? 'eye' : 'user'" :size="18" />
    </div>

    <div class="message-bubble">
      <div class="message-content">
        <!-- 空内容 + 流式中 = 显示 typing 动画 -->
        <span v-if="message.isStreaming && !message.content" class="typing-dots">
          <span></span><span></span><span></span>
        </span>
        <template v-else>
          {{ message.content }}
          <span v-if="message.isStreaming" class="streaming-cursor">▎</span>
        </template>
      </div>
      <div class="message-footer">
        <span class="message-time">{{ formattedTime }}</span>
        <AudioPlayer
          v-if="message.role === 'assistant' && !message.isStreaming"
          :message-id="message.id"
          :text="message.content"
          :audio-base64="message.audioBase64"
        />
      </div>
    </div>
  </div>
</template>

<script>
import AudioPlayer from './AudioPlayer.vue'
import AppIcon from './AppIcon.vue'

export default {
  name: 'ChatMessage',
  components: { AudioPlayer, AppIcon },
  props: {
    message: {
      type: Object,
      required: true,
      // { id, role: 'user'|'assistant', content: string,
      //   isStreaming?: boolean, audioBase64?: string, timestamp?: number }
    },
  },
  computed: {
    formattedTime() {
      const ts = this.message.timestamp || Date.now()
      const d = new Date(ts)
      const h = String(d.getHours()).padStart(2, '0')
      const m = String(d.getMinutes()).padStart(2, '0')
      return `${h}:${m}`
    },
  },
}
</script>

<style scoped>
.chat-message {
  display: flex;
  margin-bottom: var(--space-2);
  animation: fade-in-up 200ms ease-out both;
}

.chat-message--user {
  justify-content: flex-end;
}

.chat-message--assistant {
  justify-content: flex-start;
}

/* ---- 头像 ---- */
.message-avatar {
  width: 28px;
  height: 28px;
  border-radius: var(--radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 2px;
}

.chat-message--assistant .message-avatar {
  margin-right: var(--space-3);
  background: linear-gradient(135deg, var(--accent-primary), #6b5ce7);
  color: #fff;
  order: 0;
}

.chat-message--user .message-avatar {
  margin-left: var(--space-3);
  background: var(--bg-elevated);
  border: 1px solid var(--border-primary);
  color: var(--text-secondary);
  order: 1;
}

.message-bubble {
  max-width: 85%;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  font-size: var(--font-size-base);
  line-height: var(--line-height-relaxed);
  word-wrap: break-word;
  overflow-wrap: break-word;
}

.chat-message--user .message-bubble {
  background: var(--accent-muted);
  border: 1px solid rgba(74, 108, 247, 0.2);
  border-bottom-right-radius: var(--radius-sm);
  color: var(--text-primary);
}

.chat-message--assistant .message-bubble {
  background: var(--bg-tertiary);
  border: 1px solid var(--border-primary);
  border-bottom-left-radius: var(--radius-sm);
  color: var(--text-primary);
}

.message-content {
  white-space: pre-wrap;
}

.streaming-cursor {
  display: inline;
  color: var(--accent-primary);
  animation: blink 0.8s step-end infinite;
  font-weight: var(--font-weight-normal);
}

/* ---- typing 三点动画 ---- */
.typing-dots {
  display: inline-flex;
  gap: 4px;
  align-items: center;
  height: 20px;
}

.typing-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--text-tertiary);
  animation: typing-bounce 1.2s ease-in-out infinite;
}

.typing-dots span:nth-child(2) { animation-delay: 0.2s; }
.typing-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes typing-bounce {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.3; }
  30% { transform: translateY(-6px); opacity: 1; }
}

.message-footer {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: var(--space-2);
  margin-top: var(--space-2);
}

.message-time {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  font-family: var(--font-mono);
}
</style>
