<template>
  <div class="chat-layout">
    <!-- 左侧: 摄像头面板 -->
    <CameraPanel
      :state="cameraState"
      :error-message="cameraError"
      :frame-count="frames.length"
      :is-paused="isCameraPaused"
      @toggle-camera="toggleCamera"
      @toggle-pause="togglePause"
      @video-ready="onVideoReady"
    />

    <!-- 右侧: 对话区域 -->
    <div class="chat-area">
      <ChatMessages
        ref="chatMessages"
        :messages="messages"
      />

      <ChatInput
        :disabled="isStreaming"
        @send="handleSend"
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
    return {
      // 消息
      messages: [],

      // 摄像头
      cameraManager: null,
      cameraState: 'off', // off | loading | active | paused | error
      cameraError: '',
      isCameraPaused: false,
      frames: [],

      // 流式状态
      isStreaming: false,
      abortController: null,

      // 费用追踪
      totalTokens: { prompt: 0, completion: 0 },
      estimatedCost: 0,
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
      // 保留 video 元素引用供 CameraManager 使用
      this.videoEl = videoEl
    },

    async toggleCamera() {
      if (this.cameraState === 'active' || this.cameraState === 'paused') {
        // 关闭摄像头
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
        const frameInterval = settings.frameInterval || 2000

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

      // 构建消息历史
      const apiMessages = this.messages
        .filter((m) => !m.isStreaming || m.id === userMsg.id)
        .map((m) => ({ role: m.role, content: m.content }))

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
            // 估算费用（简单模型）
            this.estimateCost(apiMessages, aiMsg.content)

            // 清空已使用的帧
            if (this.cameraManager) {
              this.cameraManager.clearFrames()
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
        const result = await transcribeAudio(payload.audioBase64, {
          format: payload.mimeType === 'audio/webm;codecs=opus' ? 'webm' : 'pcm',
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
        const result = await synthesizeSpeech(payload.text)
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
  height: 100%;
}

.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  min-height: 0;
}
</style>
