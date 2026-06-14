<template>
  <div class="chat-layout">
    <!-- 上方: 摄像头面板（仅开启时显示，带过渡动画） -->
    <transition name="camera-slide">
      <CameraPanel
        v-if="cameraState !== 'off'"
        :state="cameraState"
        :error-message="cameraError"
        :frame-count="frames.length"
        :is-paused="isCameraPaused"
        @toggle-camera="toggleCamera"
        @toggle-pause="togglePause"
        @video-ready="onVideoReady"
      />
    </transition>

    <!-- 下方: 对话区域 -->
    <div class="chat-area">
      <ChatMessages
        ref="chatMessages"
        :messages="messages"
        :camera-active="cameraState === 'active' || cameraState === 'paused'"
      />

      <ChatInput
        :disabled="isStreaming"
        :camera-state="cameraState"
        :voice-mode="voiceMode"
        :voice-state="voiceState"
        @send="handleSend"
        @toggle-camera="toggleCamera"
      />

      <CostDisplay
        :tokens="totalTokens"
        :cost="estimatedCost"
      />
    </div>
  </div>
</template>

<script>
import CameraManager from '../services/camera'
import { VoiceChatRecorder } from '../services/audioRecorder'
import AudioPlayerService from '../services/audioPlayer'
import { getMessages, setMessages, getCost, setCost } from '../services/chatStore'
import { streamChatWithCallback } from '../api/chat'
import { transcribeAudio } from '../api/asr'
import { synthesizeSpeech } from '../api/tts'
import CameraPanel from '../components/CameraPanel.vue'
import ChatMessages from '../components/ChatMessages.vue'
import ChatInput from '../components/ChatInput.vue'
import CostDisplay from '../components/CostDisplay.vue'

let msgCounter = 0

export default {
  name: 'ChatView',
  components: {
    CameraPanel,
    ChatMessages,
    ChatInput,
    CostDisplay,
  },

  data() {
    const savedCost = getCost()
    return {
      // 消息（从全局 store 恢复）
      messages: getMessages(),

      // 摄像头
      cameraManager: null,
      cameraState: 'off', // off | loading | active | paused | error
      cameraError: '',
      isCameraPaused: false,
      frames: [],

      // 流式状态
      isStreaming: false,
      abortController: null,

      // 语音对话模式
      voiceMode: false,
      voiceRecorder: null,
      voiceState: 'idle',     // idle | listening | speaking | waiting
      ttsPlayer: null,

      // 费用追踪（从全局 store 恢复）
      totalTokens: savedCost.totalTokens,
      estimatedCost: savedCost.estimatedCost,
    }
  },

  created() {
    this.cameraManager = new CameraManager()
  },

  mounted() {
    // 监听 EventBus 事件
    this.$root.$on('recording-end', this.handleRecordingEnd)
    this.$root.$on('recording-error', this.handleRecordingError)
    this.$root.$on('tts-request', this.handleTTSRequest)
  },

  beforeDestroy() {
    this.$root.$off('recording-end', this.handleRecordingEnd)
    this.$root.$off('recording-error', this.handleRecordingError)
    this.$root.$off('tts-request', this.handleTTSRequest)

    // 清理资源
    this.stopVoiceMode()
    if (this.abortController) {
      this.abortController.abort()
    }
    if (this.cameraManager) {
      this.cameraManager.stop()
    }
  },

  methods: {
    /* ================================================================
     * 摄像头
     * ================================================================ */
    onVideoReady(videoEl) {
      this.videoEl = videoEl
    },

    async toggleCamera() {
      if (this.cameraState === 'active' || this.cameraState === 'paused') {
        // 关闭摄像头 → 同时关闭语音模式
        this.stopVoiceMode()
        if (this.frameSyncTimer) {
          clearInterval(this.frameSyncTimer)
          this.frameSyncTimer = null
        }
        this.cameraManager.stop()
        this.cameraState = 'off'
        this.isCameraPaused = false
        this.frames = []
        return
      }

      try {
        this.cameraState = 'loading'
        this.cameraError = ''

        // 等待 video 元素准备好
        if (!this.videoEl) {
          await this.$nextTick()
          // 重新尝试获取 video 引用
          if (!this.videoEl) {
            throw new Error('Video element not ready')
          }
        }

        // 加载设置
        const settings = this.loadSettings()
        const frameInterval = settings.frameInterval || 3000

        await this.cameraManager.start(this.videoEl, {
          width: settings.frameWidth || 640,
          height: settings.frameHeight || 480,
        })
        this.cameraManager.startCapture(frameInterval)

        // 定时同步帧
        this.frameSyncTimer = setInterval(() => {
          this.frames = this.cameraManager.getFrames()
        }, 500)

        this.cameraState = 'active'
        this.isCameraPaused = false

        // 自动开启语音对话模式
        this.startVoiceMode()
      } catch (err) {
        console.error('Camera error:', err)
        this.cameraState = 'error'
        if (err.name === 'NotAllowedError') {
          this.cameraError = '摄像头权限被拒绝，请在浏览器设置中允许访问摄像头'
        } else if (err.name === 'NotFoundError') {
          this.cameraError = '未检测到摄像头设备'
        } else {
          this.cameraError = err.message || '摄像头启动失败'
        }
      }
    },

    togglePause() {
      if (this.isCameraPaused) {
        this.cameraManager.resume()
        this.isCameraPaused = false
        this.cameraState = 'active'
      } else {
        this.cameraManager.pause()
        this.isCameraPaused = true
        this.cameraState = 'paused'
      }
    },

    /* ================================================================
     * 语音对话模式
     * ================================================================ */
    async startVoiceMode() {
      if (this.voiceRecorder) return

      try {
        this.voiceRecorder = new VoiceChatRecorder({
          onSpeechStart: () => {
            this.voiceState = 'speaking'
          },
          onSpeechEnd: async (audioBase64) => {
            // 语音段结束 → ASR 识别 → 自动发送
            await this.handleVoiceSpeech(audioBase64)
          },
          onLevel: (/* rms */) => {
            // 可用于音量指示器
          },
          onStateChange: (state) => {
            this.voiceState = state
          },
        })

        await this.voiceRecorder.start()
        this.voiceMode = true
      } catch (err) {
        console.error('Failed to start voice mode:', err)
        this.voiceMode = false
        this.voiceRecorder = null
        // 语音模式启动失败不影响摄像头使用
      }
    },

    async handleVoiceSpeech(audioBase64) {
      // 避免与流式回复冲突
      if (this.isStreaming) return

      try {
        const result = await transcribeAudio(audioBase64, {
          format: 'pcm',
          rate: 16000,
        })
        const text = (result.text || '').trim()
        if (!text) return

        // 填入输入框并自动发送
        this.$root.$emit('asr-result', { text, autoSend: true })
      } catch (err) {
        console.error('Voice ASR error:', err)
      }
    },

    stopVoiceMode() {
      if (this.voiceRecorder) {
        this.voiceRecorder.stop()
        this.voiceRecorder = null
      }
      // 停止正在播放的 TTS
      if (this.ttsPlayer) {
        this.ttsPlayer.stop()
        this.ttsPlayer = null
      }
      this.voiceMode = false
      this.voiceState = 'idle'
    },

    startTTS(text) {
      if (!text || !this.voiceMode) return
      // 停止之前的播放
      if (this.ttsPlayer) {
        this.ttsPlayer.stop()
        this.ttsPlayer = null
      }
      const settings = this.loadSettings()
      synthesizeSpeech(text, { voice: settings.ttsVoice || 'Cherry' }).then((result) => {
        if (!this.voiceMode) return
        this.ttsPlayer = new AudioPlayerService()
        this.ttsPlayer.onEnded(() => { this.ttsPlayer = null })
        this.ttsPlayer.play(result.audio_base64)
      }).catch((err) => {
        console.error('TTS error:', err)
      })
    },

    async autoPlayTTS(text) {
      if (!text || !this.voiceMode) return
      try {
        // 停止之前的播放
        if (this.ttsPlayer) {
          this.ttsPlayer.stop()
        }

        const result = await synthesizeSpeech(text)
        if (!this.voiceMode) return // 可能在等待期间关闭了

        this.ttsPlayer = new AudioPlayerService()
        this.ttsPlayer.onEnded(() => {
          this.ttsPlayer = null
        })
        await this.ttsPlayer.play(result.audio_base64)
      } catch (err) {
        console.error('Auto-TTS error:', err)
        this.ttsPlayer = null
      }
    },

    /* ================================================================
     * 对话
     * ================================================================ */
    handleSend(text) {
      if (this.isStreaming || !text.trim()) return

      // 取消上一个流
      if (this.abortController) {
        this.abortController.abort()
      }

      // 获取当前帧
      const currentFrames = this.cameraManager ? this.cameraManager.getFrames() : []

      // 添加用户消息
      const userMsg = {
        id: `msg-${++msgCounter}`,
        role: 'user',
        content: text.trim(),
        timestamp: Date.now(),
      }
      this.messages.push(userMsg)
      setMessages(this.messages)

      // 添加占位 AI 消息（流式填充）
      const aiMsg = {
        id: `msg-${++msgCounter}`,
        role: 'assistant',
        content: '',
        isStreaming: true,
        timestamp: Date.now(),
      }
      this.messages.push(aiMsg)
      this.isStreaming = true

      // 构建消息历史（系统提示在最前）
      const apiMessages = [
        {
          role: 'system',
          content: '你是一个友好的视觉对话助手，能通过摄像头看到用户身边的画面。请用自然、口语化的方式直接回应用户，像朋友视频聊天一样。要简洁、直接，不要长篇大论、不要列出选项、不要自我解释你是AI。用户问你看到了什么，你就描述画面；用户跟你聊画面里的内容，你就顺着聊。',
        },
        ...this.messages
          .filter((m) => !m.isStreaming || m.id === userMsg.id)
          .map((m) => ({ role: m.role, content: m.content })),
      ]

      // 发起 SSE 流式请求
      this.abortController = streamChatWithCallback(
        apiMessages,
        currentFrames,
        {
          onChunk: (delta) => {
            aiMsg.content += delta
          },
          onDone: () => {
            aiMsg.isStreaming = false
            this.isStreaming = false
            this.abortController = null
            // 估算费用
            this.estimateCost(apiMessages, aiMsg.content)
            setMessages(this.messages)
            setCost(this.totalTokens, this.estimatedCost)

            // 清空已使用的帧
            if (this.cameraManager) {
              this.cameraManager.clearFrames()
            }

            // 语音模式：立即为最终文本合成 TTS
            if (this.voiceMode && aiMsg.content) {
              this.startTTS(aiMsg.content)
            }
          },
          onError: (err) => {
            console.error('Stream error:', err)
            aiMsg.content = aiMsg.content || `[错误] ${err.message}`
            aiMsg.isStreaming = false
            this.isStreaming = false
            this.abortController = null
          },
        }
      )
    },

    estimateCost(messages, response) {
      // 粗估算：中文约 1.5 字符/token
      const promptText = messages.map((m) => m.content).join('')
      const promptTokens = Math.ceil(promptText.length / 1.5)
      const completionTokens = Math.ceil(response.length / 1.5)

      this.totalTokens.prompt += promptTokens
      this.totalTokens.completion += completionTokens

      // 百炼 qwen-plus 定价: ¥0.0008/1K prompt_tokens, ¥0.002/1K completion_tokens
      const promptCost = (promptTokens / 1000) * 0.0008
      const completionCost = (completionTokens / 1000) * 0.002
      this.estimatedCost += promptCost + completionCost
    },

    /* ================================================================
     * ASR 语音识别
     * ================================================================ */
    async handleRecordingEnd(payload) {
      try {
        // PCM Int16 16kHz mono — 直接发送给百度 ASR
        const result = await transcribeAudio(payload.audioBase64, {
          format: 'pcm',
          rate: 16000,
        })
        this.$root.$emit('asr-result', { text: result.text })
      } catch (err) {
        console.error('ASR error:', err)
        this.$root.$emit('asr-result', { text: '' })
      }
    },

    handleRecordingError(message) {
      console.warn('Recording error:', message)
    },

    /* ================================================================
     * TTS 语音合成
     * ================================================================ */
    async handleTTSRequest(payload) {
      try {
        const settings = this.loadSettings()
        const result = await synthesizeSpeech(payload.text, {
          voice: settings.ttsVoice || 'Cherry',
        })
        this.$root.$emit('tts-response', {
          audioBase64: result.audio_base64,
          format: result.format,
        })
      } catch (err) {
        console.error('TTS error:', err)
      }
    },

    /* ================================================================
     * 设置持久化
     * ================================================================ */
    loadSettings() {
      try {
        const raw = localStorage.getItem('vision-chat-ai-settings')
        return raw ? JSON.parse(raw) : {}
      } catch {
        return {}
      }
    },
  },
}
</script>

<style scoped>
.chat-layout {
  display: flex;
  flex-direction: column;
  height: 100%;
}

/* 摄像头面板 — 自适应 4:3 比例，不强制高度 */
.chat-layout > .camera-panel {
  flex: 0 0 auto;
  min-height: 200px;
  max-height: 45vh;
  margin: var(--space-3) var(--space-4) 0;
}

/* 未开摄像头时让 chat 区填满 */
.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  min-height: 0;
  padding: var(--space-4) var(--space-6);
}

/* ---- 摄像头面板过渡动画 ---- */
.camera-slide-enter-active,
.camera-slide-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.camera-slide-enter,
.camera-slide-leave-to {
  max-height: 0;
  opacity: 0;
  transform: translateY(-12px);
}

.camera-slide-enter-to,
.camera-slide-leave {
  max-height: 50vh;
  opacity: 1;
  transform: translateY(0);
}
</style>
