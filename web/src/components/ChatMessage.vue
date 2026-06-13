<template>
  <div
    class="chat-message"
    :class="[
      `chat-message--${message.role}`,
      { 'chat-message--streaming': message.isStreaming }
    ]"
  >
    <div class="message-bubble">
      <div class="message-content">
        {{ message.content }}
        <span v-if="message.isStreaming" class="streaming-cursor">▎</span>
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

export default {
  name: 'ChatMessage',
  components: { AudioPlayer },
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
  margin-bottom: var(--space-4);
  animation: fade-in-up 200ms ease-out both;
}

.chat-message--user {
  justify-content: flex-end;
}

.chat-message--assistant {
  justify-content: flex-start;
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
