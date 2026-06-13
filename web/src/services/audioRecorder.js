/**
 * MicRecorder — manages microphone access and audio recording.
 *
 * Uses the browser MediaRecorder API. On stop, returns the recorded
 * audio as a base64-encoded string (WebM container).
 *
 * Usage:
 *   const mr = new MicRecorder()
 *   await mr.start()
 *   // ... user speaks ...
 *   const { audioBase64, duration, mimeType } = await mr.stop()
 */

export class MicRecorder {
  constructor() {
    this._stream = null
    this._recorder = null
    this._chunks = []
    this._startTime = null
    this._mimeType = 'audio/webm'
  }

  /**
   * Start recording from the microphone.
   * @returns {Promise<void>}
   */
  async start() {
    if (this._recorder && this._recorder.state === 'recording') {
      return
    }

    this._chunks = []

    this._stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        sampleRate: 16000,
        channelCount: 1,
        echoCancellation: true,
        noiseSuppression: true,
      },
    })

    // Prefer webm; fall back to the browser's default
    const mime = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
      ? 'audio/webm;codecs=opus'
      : this._mimeType

    this._recorder = new MediaRecorder(this._stream, { mimeType: mime })
    this._mimeType = mime

    this._recorder.ondataavailable = (event) => {
      if (event.data && event.data.size > 0) {
        this._chunks.push(event.data)
      }
    }

    this._recorder.start()
    this._startTime = Date.now()
  }

  /**
   * Stop recording and return the audio data.
   * @returns {Promise<{ audioBase64: string, duration: number, mimeType: string }>}
   */
  async stop() {
    return new Promise((resolve, reject) => {
      if (!this._recorder) {
        reject(new Error('No active recorder'))
        return
      }

      this._recorder.onstop = async () => {
        const duration = Date.now() - this._startTime

        // Clean up the stream
        if (this._stream) {
          this._stream.getTracks().forEach((t) => t.stop())
          this._stream = null
        }

        if (this._chunks.length === 0) {
          reject(new Error('No audio data recorded'))
          return
        }

        const blob = new Blob(this._chunks, { type: this._mimeType })
        const buffer = await blob.arrayBuffer()
        const bytes = new Uint8Array(buffer)

        // Convert to base64
        let binary = ''
        for (let i = 0; i < bytes.byteLength; i++) {
          binary += String.fromCharCode(bytes[i])
        }
        const audioBase64 = btoa(binary)

        resolve({
          audioBase64,
          duration,
          mimeType: this._mimeType,
        })
      }

      this._recorder.onerror = () => {
        reject(new Error('Recorder error'))
      }

      this._recorder.stop()
    })
  }

  /**
   * @returns {boolean}
   */
  isRecording() {
    return !!this._recorder && this._recorder.state === 'recording'
  }

  /**
   * Cancel recording without returning data.
   */
  cancel() {
    if (this._recorder && this._recorder.state === 'recording') {
      this._recorder.onstop = null
      this._recorder.stop()
    }
    if (this._stream) {
      this._stream.getTracks().forEach((t) => t.stop())
      this._stream = null
    }
    this._chunks = []
    this._startTime = null
  }
}

export default MicRecorder
