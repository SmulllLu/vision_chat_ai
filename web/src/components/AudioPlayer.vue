<template>
  <button
    class="audio-player"
    :class="{ 'audio-player--playing': isPlaying, 'audio-player--loading': isLoading }"
    :title="titleText"
    :disabled="isLoading"
    @click="toggle"
  >
    <span v-if="isLoading" class="audio-icon audio-icon--spin">⟳</span>
    <span v-else-if="isPlaying" class="audio-icon">⏹</span>
    <span v-else class="audio-icon">🔊</span>
  </button>
</template>

<script>
import AudioPlayerService from '../services/audioPlayer'

export default {
  name: 'AudioPlayer',
  props: {
    messageId: { type: String, required: true },
    text: { type: String, required: true },
    audioBase64: { type: String, default: null },
  },
  data() {
    return {
      isPlaying: false,
      isLoading: false,
      _player: null,
      _cachedAudio: this.audioBase64 || null,
    }
  },
  computed: {
    titleText() {
      if (this.isLoading) return '加载中...'
      if (this.isPlaying) return '停止播放'
      return '朗读回复'
    },
  },
  beforeDestroy() {
    if (this._player) {
      this._player.stop()
    }
  },
  methods: {
    async toggle() {
      if (this.isPlaying) {
        this.stop()
        return
      }
      await this.play()
    },

    async play() {
      try {
        this.isLoading = true

        // 如果已有缓存的音频，直接播放
        if (this._cachedAudio) {
          await this._doPlay(this._cachedAudio)
          return
        }

        // 否则请求父组件获取 TTS 音频
        this.$root.$emit('tts-request', {
          messageId: this.messageId,
          text: this.text,
        })

        // 等待 TTS 响应（通过事件回传）
        const handler = ({ audioBase64, format }) => {
          this._cachedAudio = audioBase64
          this._doPlay(audioBase64, format)
        }
        this.$root.$on('tts-response', handler)
        // 10 秒超时
        setTimeout(() => {
          this.$root.$off('tts-response', handler)
          if (this.isLoading) {
            this.isLoading = false
          }
        }, 10000)
      } catch (err) {
        console.error('TTS play error:', err)
        this.isLoading = false
      }
    },

    async _doPlay(audioBase64, format = 'mp3') {
      try {
        if (!this._player) {
          this._player = new AudioPlayerService()
          this._player.onEnded(() => {
            this.isPlaying = false
          })
        }
        const mimeType = format === 'mp3' ? 'audio/mp3' : 'audio/wav'
        await this._player.play(audioBase64, mimeType)
        this.isLoading = false
        this.isPlaying = true
      } catch (err) {
        console.error('Audio playback failed:', err)
        this.isLoading = false
        this.isPlaying = false
      }
    },

    stop() {
      if (this._player) {
        this._player.stop()
      }
      this.isPlaying = false
    },
  },
}
</script>

<style scoped>
.audio-player {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: var(--radius-full);
  background: transparent;
  color: var(--text-tertiary);
  cursor: pointer;
  transition: color 150ms ease, background 150ms ease;
  flex-shrink: 0;
}

.audio-player:hover {
  color: var(--accent-primary);
  background: var(--accent-muted);
}

.audio-player--playing {
  color: var(--accent-primary);
}

.audio-player--loading {
  color: var(--text-tertiary);
  cursor: wait;
}

.audio-icon {
  font-size: 12px;
  line-height: 1;
}

.audio-icon--spin {
  animation: spin 0.8s linear infinite;
}
</style>
