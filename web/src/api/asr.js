/**
 * 语音识别 API — POST /api/v1/asr
 *
 * 将音频 base64 发送到后端进行语音转文字。
 * 注意：浏览器 MediaRecorder 输出 WebM Opus，后端可能期望 PCM。
 *   Phase 1 传 format: "webm" 待后端支持，Phase 2 前端直接采集 PCM。
 */

import apiClient from './index'

/**
 * @param {string} audioBase64 — base64 编码的音频数据
 * @param {object} options — {format, rate}
 * @returns {Promise<{text: string, confidence: number|null}>}
 */
export async function transcribeAudio(audioBase64, options = {}) {
  const res = await apiClient.post('/asr', {
    audio_base64: audioBase64,
    format: options.format || 'webm',
    rate: options.rate || 16000,
  })
  return res.data // { text, confidence }
}
