<template>
  <header class="header">
    <div class="header-inner">
      <router-link to="/" class="header-brand">
        <AppIcon name="eye" :size="22" class="brand-icon" />
        <span class="brand-text">Vision Chat AI</span>
      </router-link>
      <nav class="header-nav">
        <router-link
          to="/settings"
          class="nav-link"
          active-class="nav-link--active"
          exact-active-class=""
        >
          <AppIcon name="settings" :size="16" class="nav-icon" />
          <span class="nav-label">设置</span>
        </router-link>
      </nav>
    </div>
  </header>
</template>

<script>
import AppIcon from './AppIcon.vue'

export default {
  name: 'HeaderBar',
  components: { AppIcon },
}
</script>

<style scoped>
.header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: var(--header-height);
  background: linear-gradient(135deg, var(--header-bg-start) 0%, var(--header-bg-end) 100%);
  border-bottom: 1px solid var(--border-primary);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  z-index: var(--z-dropdown);
}

.header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  padding: 0 var(--space-6);
  max-width: 100%;
}

.header-brand {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  color: var(--text-primary);
  text-decoration: none;
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-lg);
  letter-spacing: var(--letter-spacing-tight);
  transition: opacity 150ms ease;
}

.header-brand:hover {
  text-decoration: none;
  opacity: 0.85;
}

.brand-icon {
  font-size: var(--font-size-xl);
  line-height: 1;
}

.brand-text {
  line-height: 1;
}

.header-nav {
  display: flex;
  align-items: center;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  transition: all 150ms ease;
  text-decoration: none;
}

.nav-link:hover {
  color: var(--text-primary);
  background: var(--bg-tertiary);
  text-decoration: none;
}

.nav-link--active {
  color: var(--accent-primary);
  background: var(--accent-muted);
}

.nav-icon {
  font-size: var(--font-size-base);
  line-height: 1;
}

.nav-label {
  line-height: 1;
}
</style>
