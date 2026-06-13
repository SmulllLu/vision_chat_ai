<template>
  <div class="chat-input">
    <AudioRecorder :disabled="disabled" />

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
      发送
    </button>
  </div>
</template>

<script>
import AudioRecorder from './AudioRecorder.vue'

export default {
  name: 'ChatInput',
  components: { AudioRecorder },
  props: {
    disabled: { type: Boolean, default: false },
    asrText: { type: String, default: '' },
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
      this.text = payload.text || ''
      this.$nextTick(() => {
        this.autoResize()
        this.$refs.textarea.focus()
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
  padding: var(--space-3) var(--space-6);
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-primary);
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
  background: var(--bg-tertiary);
  border: 1px solid var(--border-primary);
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
  padding: var(--space-2) var(--space-5);
  background: var(--accent-primary);
  color: #fff;
  border: none;
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  cursor: pointer;
  transition: all 150ms ease;
  flex-shrink: 0;
  height: 40px;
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
