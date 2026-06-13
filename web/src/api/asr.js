/**
 * 语音识别 API — POST /api/v1/asr
 *
 * 将 PCM 音频 base64 发送到后端进行语音转文字。
 * 前端 AudioContext 直接采集 PCM Int16 16kHz mono。
 */

import apiClient from './index'

/**
 * @param {string} audioBase64 — base64 编码的 PCM Int16 音频
 * @param {object} options — {format, rate}
 * @returns {Promise<{text: string, confidence: number|null}>}
 */
export async function transcribeAudio(audioBase64, options = {}) {
  const res = await apiClient.post('/asr', {
    audio_base64: audioBase64,
    format: options.format || 'pcm',
    rate: options.rate || 16000,
  })
  return res.data // { text, confidence }
}
