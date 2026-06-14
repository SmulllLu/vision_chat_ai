/**
 * 全局消息存储 — 路由切换时保留聊天记录
 */
const store = {
  messages: [],
  totalTokens: { prompt: 0, completion: 0 },
  estimatedCost: 0,
}

export function getMessages() {
  return store.messages
}

export function setMessages(messages) {
  store.messages = messages
}

export function addMessage(msg) {
  store.messages.push(msg)
}

export function getCost() {
  return {
    totalTokens: { ...store.totalTokens },
    estimatedCost: store.estimatedCost,
  }
}

export function setCost(tokens, cost) {
  store.totalTokens = { ...tokens }
  store.estimatedCost = cost
}

export default store
