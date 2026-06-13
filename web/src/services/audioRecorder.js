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
    return new Promise((resolve, reject) => {
      if (!this.processorNode) {
        reject(new Error('No active recorder'))
        return
      }

      const duration = Date.now() - this.startTime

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
        reject(new Error('No audio data recorded'))
        return
      }

      // Concatenate all PCM chunks
      const totalLength = this.pcmChunks.reduce((sum, c) => sum + c.length, 0)
      const pcmData = new Int16Array(totalLength)
      let offset = 0
      for (const chunk of this.pcmChunks) {
        pcmData.set(chunk, offset)
        offset += chunk.length
      }

      // Convert to base64
      const bytes = new Uint8Array(pcmData.buffer)
      let binary = ''
      for (let i = 0; i < bytes.byteLength; i++) {
        binary += String.fromCharCode(bytes[i])
      }
      const audioBase64 = btoa(binary)

      // Cleanup
      this.processorNode = null
      this.audioSource = null
      this.audioContext = null
      this.mediaStream = null
      this.pcmChunks = null

      resolve({
        audioBase64,
        duration,
        mimeType: 'audio/pcm',
      })
    })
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

export default MicRecorder
