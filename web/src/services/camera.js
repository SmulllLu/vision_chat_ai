/**
 * CameraManager — manages webcam access, frame capture, and frame buffering.
 *
 * Usage:
 *   const cm = new CameraManager()
 *   await cm.start(videoElement)
 *   cm.startCapture(2000)            // capture every 2s
 *   const frames = cm.getFrames()   // base64[]
 */

export class CameraManager {
  constructor() {
    this._stream = null
    this._videoEl = null
    this._canvas = null
    this._ctx = null
    this._intervalId = null
    this._frames = []
    this._maxFrames = 1
    this._width = 240
    this._height = 180
    this._quality = 0.5
    this._isPaused = false
  }

  /**
   * Request camera access and bind the stream to a <video> element.
   * @param {HTMLVideoElement} videoElement
   * @param {{ width?: number, height?: number }} [constraints]
   */
  async start(videoElement, constraints = {}) {
    if (this._stream) {
      this.stop()
    }

    const width = constraints.width || this._width
    const height = constraints.height || this._height

    this._stream = await navigator.mediaDevices.getUserMedia({
      video: { width, height },
      audio: false,
    })

    this._videoEl = videoElement
    this._videoEl.srcObject = this._stream
    this._videoEl.playsInline = true
    await this._videoEl.play()

    // Create offscreen canvas for frame capture
    this._canvas = document.createElement('canvas')
    this._canvas.width = width
    this._canvas.height = height
    this._ctx = this._canvas.getContext('2d')

    this._width = width
    this._height = height
    this._isPaused = false
  }

  /**
   * Stop camera and clean up all resources.
   */
  stop() {
    this.stopCapture()
    if (this._stream) {
      this._stream.getTracks().forEach((t) => t.stop())
      this._stream = null
    }
    if (this._videoEl) {
      this._videoEl.srcObject = null
      this._videoEl = null
    }
    this._canvas = null
    this._ctx = null
    this._frames = []
    this._isPaused = false
  }

  /**
   * Capture a single frame from the video as a JPEG base64 string.
   * @returns {string | null} base64 data URL string, or null if not active
   */
  captureFrame() {
    if (!this._ctx || !this._videoEl || this._isPaused) return null

    this._ctx.drawImage(this._videoEl, 0, 0, this._width, this._height)
    const base64 = this._canvas.toDataURL('image/jpeg', this._quality)
    // Strip the data URL prefix, keep only base64 content
    const b64Content = base64.split(',')[1]

    // FIFO buffer
    if (this._frames.length >= this._maxFrames) {
      this._frames.shift()
    }
    this._frames.push(b64Content)

    return b64Content
  }

  /**
   * Start periodic frame capture.
   * @param {number} intervalMs — capture interval in milliseconds
   */
  startCapture(intervalMs = 2000) {
    if (this._intervalId) return
    // Capture one frame immediately
    this.captureFrame()
    this._intervalId = setInterval(() => this.captureFrame(), intervalMs)
  }

  /**
   * Stop periodic frame capture.
   */
  stopCapture() {
    if (this._intervalId) {
      clearInterval(this._intervalId)
      this._intervalId = null
    }
  }

  /**
   * Pause frame capture (keeps camera on).
   */
  pause() {
    this._isPaused = true
    this.stopCapture()
  }

  /**
   * Resume frame capture.
   * @param {number} intervalMs
   */
  resume(intervalMs = 2000) {
    this._isPaused = false
    this.startCapture(intervalMs)
  }

  /**
   * @returns {string[]} array of base64-encoded JPEG frames
   */
  getFrames() {
    return [...this._frames]
  }

  /**
   * Clear the frame buffer.
   */
  clearFrames() {
    this._frames = []
  }

  /**
   * @returns {boolean}
   */
  isActive() {
    return !!this._stream && !this._isPaused
  }

  /**
   * @returns {boolean}
   */
  isPaused() {
    return this._isPaused
  }

  /**
   * @returns {boolean}
   */
  hasStream() {
    return !!this._stream
  }

  /**
   * @returns {MediaStream|null}
   */
  getStream() {
    return this._stream
  }

  /**
   * @returns {{ width: number, height: number }}
   */
  getDimensions() {
    return { width: this._width, height: this._height }
  }
}

export default CameraManager
