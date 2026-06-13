/**
 * 视觉分析 API — POST /api/v1/vision
 *
 * 将图片帧发送到后端进行视觉识别，返回文字描述。
 */

import apiClient from './index'

/**
 * @param {string[]} imagesBase64 — base64 编码的 JPEG 图片帧
 * @param {object} options — {prompt, maxTokens}
 * @returns {Promise<{description: string, usage: object}>}
 */
export async function analyzeVision(imagesBase64, options = {}) {
  const res = await apiClient.post('/vision', {
    images_base64: imagesBase64,
    prompt: options.prompt || '请描述这张图片中的内容。',
    max_tokens: options.maxTokens || 1024,
  })
  return res.data // { description, usage }
}
