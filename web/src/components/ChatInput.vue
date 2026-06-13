<template>
  <div class="chat-input">
    <AudioRecorder :disabled="disabled" />

    <button
      class="camera-btn"
      :class="{ 'camera-btn--active': isCameraActive }"
      :title="isCameraActive ? '关闭摄像头' : '打开摄像头'"
      @click="$emit('toggle-camera')"
    >
      <AppIcon :name="isCameraActive ? 'camera' : 'camera-off'" :size="20" />
    </button>

    <!-- 语音模式指示器 -->
    <div v-if="voiceMode" class="voice-indicator" :class="'voice-indicator--' + voiceState">
      <span class="voice-dot"></span>
      <span class="voice-label">{{ voiceStateLabel }}</span>
    </div>

    <div class="input-wrapper">
      <textarea
        ref="textarea"
        class="input-textarea"
        :value="text"
        :disabled="disabled"
        :placeholder="disabled ? 'AI 正在回复...' : '输入消息... (Enter 发送，Shift+Enter 换行)'"
        :rows="1"
        @input="onInput"
        @keydown="onKeydown"
      ></textarea>
    </div>

    <button
      class="send-btn"
      :disabled="!canSend"
      @click="send"
      title="发送消息"
    >
      <AppIcon name="send" :size="18" />
    </button>
  </div>
</template>

<script>
import AudioRecorder from './AudioRecorder.vue'
import AppIcon from './AppIcon.vue'

export default {
  name: 'ChatInput',
  components: { AudioRecorder, AppIcon },
  props: {
    disabled: { type: Boolean, default: false },
    asrText: { type: String, default: '' },
    cameraState: { type: String, default: 'off' },
    voiceMode: { type: Boolean, default: false },
    voiceState: { type: String, default: 'idle' },
  },
  data() {
    return {
      text: '',
    }
  },
  computed: {
    canSend() {
      return !this.disabled && this.text.trim().length > 0
    },
    isCameraActive() {
      return this.cameraState === 'active' || this.cameraState === 'paused'
    },
    voiceStateLabel() {
      const map = {
        listening: '倾听中...',
        speaking: '识别中...',
        waiting: '思考中...',
        idle: '',
      }
      return map[this.voiceState] || ''
    },
  },
  watch: {
    asrText(val) {
      if (val) {
        // ASR 识别结果回填到输入框
        this.text = val
        this.$nextTick(() => {
          this.autoResize()
          this.$refs.textarea.focus()
        })
      }
    },
  },
  methods: {
    onInput(e) {
      this.text = e.target.value
      this.autoResize()
    },

    onKeydown(e) {
      // Enter 发送（Shift+Enter 换行）
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault()
        this.send()
      }
    },

    send() {
      const trimmed = this.text.trim()
      if (!trimmed || this.disabled) return

      this.$emit('send', trimmed)
      this.text = ''
      this.$nextTick(() => {
        this.autoResize()
      })
    },

    autoResize() {
      const el = this.$refs.textarea
      if (!el) return
      // 重置高度再计算 scrollHeight
      el.style.height = 'auto'
      const minH = 40
      const maxH = 120
      const newH = Math.min(Math.max(el.scrollHeight, minH), maxH)
      el.style.height = newH + 'px'
    },
  },

  mounted() {
    // 监听 ASR 结果
    this.$root.$on('asr-result', (payload) => {
      const recognizedText = (payload.text || '').trim()
      if (!recognizedText) return

      this.text = recognizedText
      this.$nextTick(() => {
        this.autoResize()
        this.$refs.textarea.focus()
        // 语音模式自动发送
        if (payload.autoSend) {
          this.send()
        }
      })
    })
  },

  beforeDestroy() {
    this.$root.$off('asr-result')
  },
}
</script>

<style scoped>
.chat-input {
  display: flex;
  align-items: flex-end;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-5);
  background: var(--glass-bg);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-card);
  margin: 0 var(--space-2) var(--space-2);
}

/* ---- 摄像头按钮 ---- */
.camera-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-full);
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--glass-border);
  cursor: pointer;
  font-size: 20px;
  transition: all 150ms ease;
  flex-shrink: 0;
  color: var(--text-secondary);
}

.camera-btn:hover {
  border-color: var(--accent-primary);
  background: var(--bg-elevated);
}

.camera-btn--active {
  background: var(--accent-muted);
  border-color: var(--accent-primary);
  box-shadow: 0 0 8px var(--accent-glow);
}

/* ---- 语音模式指示器 ---- */
.voice-indicator {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0 var(--space-2);
  height: 32px;
  border-radius: var(--radius-full);
  background: var(--bg-tertiary);
  border: 1px solid var(--border-primary);
  flex-shrink: 0;
  transition: all 200ms ease;
}

.voice-indicator--listening {
  border-color: var(--border-primary);
}

.voice-indicator--speaking {
  border-color: var(--accent-primary);
  background: var(--accent-muted);
}

.voice-indicator--waiting {
  border-color: var(--yellow-primary);
  background: var(--yellow-muted);
}

.voice-dot {
  width: 8px;
  height: 8px;
  border-radius: var(--radius-full);
  background: var(--green-primary);
  flex-shrink: 0;
}

.voice-indicator--speaking .voice-dot {
  background: var(--accent-primary);
  animation: voice-pulse 0.6s ease infinite;
}

.voice-indicator--waiting .voice-dot {
  background: var(--yellow-primary);
  animation: voice-pulse 1.5s ease infinite;
}

.voice-label {
  font-size: var(--font-size-xs);
  color: var(--text-secondary);
  white-space: nowrap;
}

@keyframes voice-pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.4; transform: scale(0.7); }
}

.input-wrapper {
  flex: 1;
  min-width: 0;
}

.input-textarea {
  display: block;
  width: 100%;
  min-height: 40px;
  max-height: 120px;
  padding: var(--space-2) var(--space-3);
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: var(--font-size-base);
  line-height: var(--line-height-normal);
  resize: none;
  outline: none;
  transition: border-color 150ms ease, box-shadow 150ms ease;
}

.input-textarea:focus {
  border-color: var(--border-focus);
  box-shadow: 0 0 0 2px var(--accent-muted);
}

.input-textarea::placeholder {
  color: var(--text-tertiary);
}

.input-textarea:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.send-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  padding: 0;
  background: var(--accent-primary);
  color: #fff;
  border: none;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 150ms ease;
  flex-shrink: 0;
}

.send-btn:hover:not(:disabled) {
  background: var(--accent-hover);
}

.send-btn:active:not(:disabled) {
  transform: scale(0.97);
}

.send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}
</style>
