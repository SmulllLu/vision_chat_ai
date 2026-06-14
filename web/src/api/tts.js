/**
 * 语音合成 API — POST /api/v1/tts
 *
 * 将文本发送到后端进行语音合成，返回 base64 音频。
 */

import apiClient from './index'

/**
 * @param {string} text — 要合成的文本
 * @param {object} options — {voice, format}
 * @returns {Promise<{audio_base64: string, format: string}>}
 */
export async function synthesizeSpeech(text, options = {}) {
  const res = await apiClient.post('/tts', {
    text,
    voice: options.voice || 'default',
    format: options.format || 'mp3',
  })
  return res.data // { audio_base64, audio_url, format }
}
