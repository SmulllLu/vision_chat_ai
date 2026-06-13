/**
 * AudioPlayer — plays TTS audio from a base64-encoded string.
 *
 * Uses the Web Audio API to decode and play audio.
 *
 * Usage:
 *   const ap = new AudioPlayer()
 *   ap.onEnded(() => console.log('done'))
 *   await ap.play(base64String, 'audio/mp3')
 *   ap.stop()
 */

export class AudioPlayer {
  constructor() {
    this._audioContext = null
    this._sourceNode = null
    this._isPlaying = false
    this._onEndedCallback = null
  }

  /**
   * Get (or lazily create) the AudioContext.
   * @returns {AudioContext}
   */
  _getContext() {
    if (!this._audioContext) {
      this._audioContext = new (window.AudioContext || window.webkitAudioContext)()
    }
    // Resume if suspended (browser autoplay policy)
    if (this._audioContext.state === 'suspended') {
      this._audioContext.resume()
    }
    return this._audioContext
  }

  /**
   * Play audio from a base64-encoded string.
   * @param {string} audioBase64 — raw base64 (no data URL prefix)
   * @param {string} mimeType — e.g. 'audio/mp3', 'audio/wav'
   * @returns {Promise<void>}
   */
  async play(audioBase64, mimeType = 'audio/mp3') {
    this.stop()

    const ctx = this._getContext()

    // Decode base64 → ArrayBuffer
    const binary = atob(audioBase64)
    const bytes = new Uint8Array(binary.length)
    for (let i = 0; i < binary.length; i++) {
      bytes[i] = binary.charCodeAt(i)
    }

    // Decode audio data
    const audioBuffer = await ctx.decodeAudioData(bytes.buffer)

    // Create source and play
    this._sourceNode = ctx.createBufferSource()
    this._sourceNode.buffer = audioBuffer
    this._sourceNode.connect(ctx.destination)

    this._sourceNode.onended = () => {
      this._isPlaying = false
      this._sourceNode = null
      if (this._onEndedCallback) {
        this._onEndedCallback()
      }
    }

    this._sourceNode.start(0)
    this._isPlaying = true
  }

  /**
   * Stop current playback.
   */
  stop() {
    if (this._sourceNode) {
      try {
        this._sourceNode.stop(0)
      } catch (_) {
        // Already stopped
      }
      this._sourceNode = null
    }
    this._isPlaying = false
  }

  /**
   * @returns {boolean}
   */
  isPlaying() {
    return this._isPlaying
  }

  /**
   * Register a callback for when playback ends.
   * @param {() => void} callback
   */
  onEnded(callback) {
    this._onEndedCallback = callback
  }
}

export default AudioPlayer
