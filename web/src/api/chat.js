/**
 * 聊天 API — 非流式 + SSE 流式对话
 *
 * SSE 格式（后端发送原始文本块）：
 *   data: <raw_text_chunk>\n\n
 *   data: [DONE]\n\n
 *
 * 注意：后端发的是纯文本块而非 JSON，直接拼接即可。
 */

import apiClient from './index'

/**
 * 非流式对话
 * @param {Array} messages — [{role, content}, ...]
 * @param {string[]} imagesBase64 — 可选，base64 编码的 JPEG 帧
 * @param {object} options — {model, max_tokens, temperature}
 * @returns {Promise<{message: object, usage: object}>}
 */
export async function sendChatMessage(messages, imagesBase64 = [], options = {}) {
  const body = {
    messages,
    images_base64: imagesBase64,
    stream: false,
    max_tokens: options.maxTokens ?? 2048,
    temperature: options.temperature ?? 0.7,
  }
  if (options.model) {
    body.model = options.model
  }
  const res = await apiClient.post('/chat', body)
  return res.data // { message: {role, content}, usage: {prompt_tokens, completion_tokens, total_tokens} }
}

/**
 * SSE 流式对话（异步生成器）
 *
 * 后端 SSE 格式：
 *   data: <纯文本块>\n\n
 *   data: [DONE]\n\n
 *
 * @param {Array} messages
 * @param {string[]} imagesBase64
 * @param {object} options — {maxTokens, temperature, signal}
 * @yields {string} 文本增量
 */
export async function* streamChat(messages, imagesBase64 = [], options = {}) {
  const body = {
    messages,
    images_base64: imagesBase64,
    stream: true,
    max_tokens: options.maxTokens ?? 2048,
    temperature: options.temperature ?? 0.7,
  }
  if (options.model) {
    body.model = options.model
  }

  const response = await fetch('/api/v1/chat/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
    signal: options.signal,
  })

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${response.statusText}`)
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })

    // SSE 行以 \n\n 分隔
    const parts = buffer.split('\n\n')
    buffer = parts.pop() || ''

    for (const part of parts) {
      if (part.startsWith('data: ')) {
        const data = part.slice(6)
        if (data === '[DONE]') {
          return // 流结束
        }
        // 后端发送的是纯文本块，直接 yield
        yield data
      }
    }
  }
}

/**
 * 回调式流式对话（简化版）
 *
 * @param {Array} messages
 * @param {string[]} imagesBase64
 * @param {object} callbacks — {onChunk, onDone, onError}
 * @param {object} options — {maxTokens, temperature}
 * @returns {AbortController} 用于取消请求
 */
export function streamChatWithCallback(messages, imagesBase64 = [], callbacks = {}, options = {}) {
  const abortController = new AbortController()
  const { onChunk, onDone, onError } = callbacks

  ;(async () => {
    try {
      const gen = streamChat(messages, imagesBase64, {
        ...options,
        signal: abortController.signal,
      })
      for await (const chunk of gen) {
        if (onChunk) onChunk(chunk)
        // 控制打字速度：每个 chunk 间隔 ~30ms（约 33 字/秒）
        await new Promise((r) => setTimeout(r, 30))
      }
      if (onDone) onDone()
    } catch (err) {
      if (err.name !== 'AbortError') {
        if (onError) onError(err)
        else console.error('SSE stream error:', err)
      }
    }
  })()

  return abortController
}
