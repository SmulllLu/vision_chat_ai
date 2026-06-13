<template>
  <div class="audio-recorder-wrapper">
    <button
      class="recorder-btn"
      :class="{
        'recorder-btn--recording': isRecording,
        'recorder-btn--processing': isProcessing,
      }"
      :disabled="disabled || isProcessing"
      :title="buttonTitle"
      @mousedown="startRecord"
      @mouseup="stopRecord"
      @mouseleave="cancelIfRecording"
      @touchstart.prevent="startRecord"
      @touchend.prevent="stopRecord"
      @touchcancel="stopRecord"
    >
      <span class="pulse-ring" v-if="isRecording"></span>
      <AppIcon name="spinner" :size="18" :spin="true" class="recorder-icon" v-if="isProcessing" />
      <AppIcon name="mic" :size="18" class="recorder-icon" v-else />
    </button>
    <span v-if="recordingDuration > 0 && isRecording" class="recording-duration">
      {{ formatDuration(recordingDuration) }}
    </span>
  </div>
</template>

<script>
import MicRecorder from '../services/audioRecorder'
import AppIcon from './AppIcon.vue'

export default {
  name: 'AudioRecorder',
  components: { AppIcon },
  props: {
    disabled: { type: Boolean, default: false },
  },
  data() {
    return {
      isRecording: false,
      isProcessing: false,
      recordingDuration: 0,
      recorderInstance: null,
      durationTimer: null,
    }
  },
  computed: {
    buttonTitle() {
      if (this.isProcessing) return '识别中...'
      if (this.isRecording) return '松开发送'
      return '按住录音'
    },
  },
  beforeDestroy() {
    this.cleanup()
  },
  methods: {
    async startRecord() {
      if (this.disabled || this.isProcessing) return

      try {
        this.recorderInstance = new MicRecorder()
        await this.recorderInstance.start()
        this.isRecording = true
        this.recordingDuration = 0

        // 计时器更新录制时长
        this.durationTimer = setInterval(() => {
          this.recordingDuration += 0.1
        }, 100)

        this.$root.$emit('recording-start')
      } catch (err) {
        console.error('Failed to start recording:', err)
        this.$root.$emit('recording-error', err.message)
      }
    },

    async stopRecord() {
      if (!this.isRecording || !this.recorderInstance) return

      this.isRecording = false
      if (this.durationTimer) {
        clearInterval(this.durationTimer)
        this.durationTimer = null
      }

      try {
        this.isProcessing = true
        const result = await this.recorderInstance.stop()
        this.$root.$emit('recording-end', {
          audioBase64: result.audioBase64,
          duration: result.duration,
          mimeType: result.mimeType,
        })
      } catch (err) {
        console.error('Failed to stop recording:', err)
        this.$root.$emit('recording-error', err.message)
      } finally {
        this.isProcessing = false
        this.recordingDuration = 0
      }
    },

    cancelIfRecording() {
      if (this.isRecording) {
        this.stopRecord()
      }
    },

    cleanup() {
      if (this.durationTimer) {
        clearInterval(this.durationTimer)
      }
      if (this.recorderInstance) {
        this.recorderInstance.cancel()
        this.recorderInstance = null
      }
      this.isRecording = false
      this.isProcessing = false
    },

    formatDuration(seconds) {
      const s = Math.floor(seconds)
      const ms = Math.floor((seconds - s) * 10)
      return `${s}.${ms}s`
    },
  },
}
</script>

<style scoped>
.audio-recorder-wrapper {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-shrink: 0;
}

.recorder-btn {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-full);
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--glass-border);
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 150ms ease;
  flex-shrink: 0;
}

.recorder-btn:hover:not(:disabled) {
  border-color: var(--accent-primary);
  background: rgba(255, 255, 255, 0.06);
}

.recorder-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.recorder-btn--recording {
  background: var(--red-muted);
  border-color: var(--red-primary);
  animation: record-pulse 2s ease infinite;
}

.recorder-btn--recording:hover:not(:disabled) {
  border-color: var(--red-primary);
  background: var(--red-muted);
}

.recorder-btn--processing {
  border-color: var(--accent-primary);
  cursor: wait;
}

.recorder-icon {
  font-size: 20px;
  line-height: 1;
}

.pulse-ring {
  position: absolute;
  inset: -4px;
  border-radius: 50%;
  border: 2px solid var(--red-primary);
  animation: pulse-ring 1.5s cubic-bezier(0.215, 0.61, 0.355, 1) infinite;
  pointer-events: none;
}

.recording-duration {
  font-size: var(--font-size-xs);
  font-family: var(--font-mono);
  color: var(--red-primary);
  white-space: nowrap;
}
</style>
