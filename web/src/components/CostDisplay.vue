<template>
  <div class="cost-display" v-if="hasData">
    <span class="cost-item">
      Tokens: <span class="cost-value">{{ totalTokens }}</span>
    </span>
    <span class="cost-separator">|</span>
    <span class="cost-item">
      ↑ <span class="cost-value">{{ promptTokens }}</span>
    </span>
    <span class="cost-separator">|</span>
    <span class="cost-item">
      ↓ <span class="cost-value">{{ completionTokens }}</span>
    </span>
    <span class="cost-separator">|</span>
    <span class="cost-item">
      Cost: <span class="cost-value cost-value--highlight">¥{{ formattedCost }}</span>
    </span>
  </div>
</template>

<script>
export default {
  name: 'CostDisplay',
  props: {
    tokens: {
      type: Object,
      default: () => ({ prompt: 0, completion: 0 }),
      // { prompt: Number, completion: Number }
    },
    cost: { type: Number, default: 0 },
  },
  computed: {
    hasData() {
      return this.tokens.prompt > 0 || this.tokens.completion > 0
    },
    promptTokens() {
      return this.tokens.prompt.toLocaleString()
    },
    completionTokens() {
      return this.tokens.completion.toLocaleString()
    },
    totalTokens() {
      return (this.tokens.prompt + this.tokens.completion).toLocaleString()
    },
    formattedCost() {
      // 保留足够的有效数字，避免显示 ¥0.000000
      if (this.cost < 0.001) return '<0.001'
      return this.cost.toFixed(4)
    },
  },
}
</script>

<style scoped>
.cost-display {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  padding: var(--space-1) var(--space-3);
  margin: 0 var(--space-2);
  background: transparent;
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-tertiary);
  opacity: 0.7;
  animation: slide-up 300ms ease both;
}

.cost-item {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  white-space: nowrap;
}

.cost-value {
  color: var(--text-secondary);
}

.cost-value--highlight {
  color: var(--accent-primary);
  background: var(--accent-muted);
  padding: 1px var(--space-1);
  border-radius: var(--radius-sm);
}

.cost-separator {
  color: var(--border-primary);
}
</style>
