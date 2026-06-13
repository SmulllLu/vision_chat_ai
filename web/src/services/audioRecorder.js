/**
 * MicRecorder — PCM audio capture from microphone.
 *
 * Uses AudioContext + ScriptProcessorNode to capture raw PCM Int16
 * samples at 16kHz mono, which matches Baidu ASR requirements.
 *
 * Usage:
 *   const mr = new MicRecorder()
 *   await mr.start()
 *   // ... user speaks ...
 *   const { audioBase64, duration } = await mr.stop()
 */

export class MicRecorder {
  constructor() {
    this.mediaStream = null
    this.audioContext = null
    this.processorNode = null
    this.audioSource = null
    this.pcmChunks = []
    this.startTime = null
    this.sampleRate = 16000
  }

  /**
   * Start recording PCM audio from the microphone.
   * @returns {Promise<void>}
   */
  async start() {
    if (this.audioContext) {
      return // already recording
    }

    this.pcmChunks = []

    // Get microphone stream
    this.mediaStream = await navigator.mediaDevices.getUserMedia({
      audio: {
        sampleRate: this.sampleRate,
        channelCount: 1,
        echoCancellation: true,
        noiseSuppression: true,
      },
    })

    // Create AudioContext at target sample rate
    this.audioContext = new (window.AudioContext || window.webkitAudioContext)({
      sampleRate: this.sampleRate,
    })

    // Resume AudioContext if suspended (required by modern browsers)
    if (this.audioContext.state === 'suspended') {
      await this.audioContext.resume()
    }

    // Create source from stream
    this.audioSource = this.audioContext.createMediaStreamSource(this.mediaStream)

    // Create ScriptProcessorNode for PCM capture
    // bufferSize: 4096 → ~4 chunks/sec at 16kHz
    this.processorNode = this.audioContext.createScriptProcessor(4096, 1, 1)

    this.processorNode.onaudioprocess = (event) => {
      if (!this.pcmChunks) return
      const input = event.inputBuffer.getChannelData(0)
      // Convert Float32 [-1,1] → Int16 PCM
      const pcm = new Int16Array(input.length)
      for (let i = 0; i < input.length; i++) {
        const s = Math.max(-1, Math.min(1, input[i]))
        pcm[i] = s < 0 ? s * 0x8000 : s * 0x7FFF
      }
      this.pcmChunks.push(pcm)
    }

    // Connect: source → processor → destination (required by spec)
    this.audioSource.connect(this.processorNode)
    this.processorNode.connect(this.audioContext.destination)

    this.startTime = Date.now()
  }

  /**
   * Stop recording and return PCM audio as base64.
   * @returns {Promise<{ audioBase64: string, duration: number, mimeType: string }>}
   */
  async stop() {
    if (!this.processorNode) {
      throw new Error('No active recorder')
    }

    const duration = Date.now() - this.startTime

    // Give the processor a small window to flush its last buffer
    // (ScriptProcessorNode is async — the last chunk may still be pending)
    await new Promise((r) => setTimeout(r, 100))

    // Disconnect processing
    try {
      this.processorNode.disconnect()
      this.audioSource.disconnect()
    } catch (_) {
      // Ignore disconnect errors
    }

    // Close audio context
    if (this.audioContext) {
      this.audioContext.close().catch(() => {})
    }

    // Stop media tracks
    if (this.mediaStream) {
      this.mediaStream.getTracks().forEach((t) => t.stop())
    }

    if (!this.pcmChunks || this.pcmChunks.length === 0) {
      // Cleanup even on failure
      this.processorNode = null
      this.audioSource = null
      this.audioContext = null
      this.mediaStream = null
      this.pcmChunks = null
      throw new Error('No audio data recorded — please hold the button longer and ensure microphone access is allowed')
    }

    // Concatenate all PCM chunks
    const totalLength = this.pcmChunks.reduce((sum, c) => sum + c.length, 0)
    const pcmData = new Int16Array(totalLength)
    let offset = 0
    for (const chunk of this.pcmChunks) {
      pcmData.set(chunk, offset)
      offset += chunk.length
    }

    // Convert to base64 (chunked to avoid call stack overflow)
    const bytes = new Uint8Array(pcmData.buffer)
    const CHUNK = 0x8000
    let binary = ''
    for (let i = 0; i < bytes.length; i += CHUNK) {
      binary += String.fromCharCode.apply(null, bytes.subarray(i, i + CHUNK))
    }
    const audioBase64 = btoa(binary)

    // Cleanup
    this.processorNode = null
    this.audioSource = null
    this.audioContext = null
    this.mediaStream = null
    this.pcmChunks = null

    return {
      audioBase64,
      duration,
      mimeType: 'audio/pcm',
    }
  }

  /**
   * @returns {boolean}
   */
  isRecording() {
    return !!this.processorNode
  }

  /**
   * Cancel recording without returning data.
   */
  cancel() {
    try {
      if (this.processorNode) {
        this.processorNode.disconnect()
      }
      if (this.audioSource) {
        this.audioSource.disconnect()
      }
    } catch (_) {
      // Ignore
    }
    if (this.audioContext) {
      this.audioContext.close().catch(() => {})
    }
    if (this.mediaStream) {
      this.mediaStream.getTracks().forEach((t) => t.stop())
    }
    this.processorNode = null
    this.audioSource = null
    this.audioContext = null
    this.mediaStream = null
    this.pcmChunks = null
    this.startTime = null
  }
}

/**
 * VoiceChatRecorder — continuous listening with client-side VAD.
 *
 * State machine: idle → listening → speaking → waiting → idle
 *
 * Usage:
 *   const vcr = new VoiceChatRecorder({
 *     onSpeechStart: () => console.log('speaking...'),
 *     onSpeechEnd: (audioBase64) => sendToASR(audioBase64),
 *     onLevel: (rms) => updateMicMeter(rms),
 *     onStateChange: (state) => updateUI(state),
 *   })
 *   await vcr.start()
 *   vcr.stop()
 */
export class VoiceChatRecorder {
  constructor(callbacks = {}) {
    this._mediaStream = null
    this._audioContext = null
    this._processorNode = null
    this._audioSource = null
    this._sampleRate = 16000

    // VAD 参数
    this._vadThreshold = 0.01      // RMS 能量阈值
    this._silenceTimeout = 2000    // 停顿多久算说话结束 (ms)
    this._minSpeechDuration = 500   // 最短有效语音 (ms)

    // 状态
    this._state = 'idle'           // idle | listening | speaking | waiting
    this._speechChunks = []        // 当前语音段的 PCM chunks
    this._speechStartTime = null
    this._lastSpeechTime = null
    this._silenceTimer = null

    // 回调
    this._callbacks = callbacks
  }

  async start() {
    if (this._audioContext) return

    this._speechChunks = []
    this._setState('listening')

    // 获取麦克风
    this._mediaStream = await navigator.mediaDevices.getUserMedia({
      audio: {
        sampleRate: this._sampleRate,
        channelCount: 1,
        echoCancellation: true,
        noiseSuppression: true,
      },
    })

    // 创建 AudioContext
    this._audioContext = new (window.AudioContext || window.webkitAudioContext)({
      sampleRate: this._sampleRate,
    })
    if (this._audioContext.state === 'suspended') {
      await this._audioContext.resume()
    }

    this._audioSource = this._audioContext.createMediaStreamSource(this._mediaStream)
    this._processorNode = this._audioContext.createScriptProcessor(4096, 1, 1)

    this._processorNode.onaudioprocess = (event) => {
      if (this._state === 'idle') return
      const input = event.inputBuffer.getChannelData(0)

      // 计算 RMS 能量
      let sumSq = 0
      for (let i = 0; i < input.length; i++) {
        sumSq += input[i] * input[i]
      }
      const rms = Math.sqrt(sumSq / input.length)

      // 回调音量级别
      if (this._callbacks.onLevel) {
        this._callbacks.onLevel(rms)
      }

      const isSpeech = rms > this._vadThreshold
      const now = Date.now()

      if (isSpeech) {
        this._lastSpeechTime = now

        if (this._state === 'listening' || this._state === 'waiting') {
          // 开始新的语音段
          this._speechChunks = []
          this._speechStartTime = now
          this._setState('speaking')
          if (this._callbacks.onSpeechStart) {
            this._callbacks.onSpeechStart()
          }
        }

        // 清除停顿计时器
        if (this._silenceTimer) {
          clearTimeout(this._silenceTimer)
          this._silenceTimer = null
        }

        // 收集 PCM
        const pcm = new Int16Array(input.length)
        for (let i = 0; i < input.length; i++) {
          const s = Math.max(-1, Math.min(1, input[i]))
          pcm[i] = s < 0 ? s * 0x8000 : s * 0x7FFF
        }
        this._speechChunks.push(pcm)
      } else if (this._state === 'speaking') {
        // 检测到停顿
        const silenceDuration = now - this._lastSpeechTime
        if (silenceDuration >= this._silenceTimeout && !this._silenceTimer) {
          this._setState('waiting')
          this._silenceTimer = setTimeout(() => {
            this._finalizeSpeech()
          }, this._silenceTimeout)
        }
      }
    }

    this._audioSource.connect(this._processorNode)
    this._processorNode.connect(this._audioContext.destination)
  }

  _finalizeSpeech() {
    this._silenceTimer = null

    const duration = this._speechStartTime
      ? Date.now() - this._speechStartTime
      : 0

    // 太短的片段忽略
    if (duration < this._minSpeechDuration || this._speechChunks.length === 0) {
      this._speechChunks = []
      this._setState('listening')
      return
    }

    // 拼接所有 PCM chunks → base64
    const totalLen = this._speechChunks.reduce((s, c) => s + c.length, 0)
    const pcmData = new Int16Array(totalLen)
    let offset = 0
    for (const chunk of this._speechChunks) {
      pcmData.set(chunk, offset)
      offset += chunk.length
    }

    const bytes = new Uint8Array(pcmData.buffer)
    const CHUNK = 0x8000
    let binary = ''
    for (let i = 0; i < bytes.length; i += CHUNK) {
      binary += String.fromCharCode.apply(null, bytes.subarray(i, i + CHUNK))
    }
    const audioBase64 = btoa(binary)

    // 回调
    if (this._callbacks.onSpeechEnd) {
      this._callbacks.onSpeechEnd(audioBase64)
    }

    // 回到 listening 状态
    this._speechChunks = []
    this._speechStartTime = null
    this._setState('listening')
  }

  _setState(newState) {
    if (this._state === newState) return
    this._state = newState
    if (this._callbacks.onStateChange) {
      this._callbacks.onStateChange(newState)
    }
  }

  stop() {
    if (this._silenceTimer) {
      clearTimeout(this._silenceTimer)
      this._silenceTimer = null
    }

    try {
      if (this._processorNode) this._processorNode.disconnect()
      if (this._audioSource) this._audioSource.disconnect()
    } catch (_) { /* ignore */ }

    if (this._audioContext) {
      this._audioContext.close().catch(() => {})
    }
    if (this._mediaStream) {
      this._mediaStream.getTracks().forEach((t) => t.stop())
    }

    this._processorNode = null
    this._audioSource = null
    this._audioContext = null
    this._mediaStream = null
    this._speechChunks = []
    this._setState('idle')
  }

  get state() {
    return this._state
  }

  isActive() {
    return this._state !== 'idle'
  }
}

export default MicRecorder
