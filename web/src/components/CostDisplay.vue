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
      return this.cost.toFixed(6)
    },
  },
}
</script>

<style scoped>
.cost-display {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-6);
  background: rgba(21, 26, 37, 0.95);
  border-top: 1px solid var(--border-subtle);
  font-family: var(--font-mono);
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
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
