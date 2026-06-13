<template>
  <svg
    class="app-icon"
    :class="[`app-icon--${name}`, spin && 'app-icon--spin']"
    :width="size"
    :height="size"
    :viewBox="icon.viewBox"
    fill="none"
    stroke="currentColor"
    :stroke-width="icon.strokeWidth || 2"
    stroke-linecap="round"
    stroke-linejoin="round"
    v-html="icon.paths"
  ></svg>
</template>

<script>
const icons = {
  eye: {
    viewBox: '0 0 24 24',
    paths: '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>',
  },
  camera: {
    viewBox: '0 0 24 24',
    paths: '<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/>',
  },
  'camera-off': {
    viewBox: '0 0 24 24',
    paths: '<path d="M1 1l22 22"/><path d="M21 21H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h3l2-3h6l1 1.5"/><path d="M9.7 16.3A4 4 0 0 1 16 10"/>',
  },
  mic: {
    viewBox: '0 0 24 24',
    paths: '<path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/>',
  },
  speaker: {
    viewBox: '0 0 24 24',
    paths: '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/>',
  },
  stop: {
    viewBox: '0 0 24 24',
    paths: '<rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>',
  },
  pause: {
    viewBox: '0 0 24 24',
    paths: '<rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/>',
  },
  play: {
    viewBox: '0 0 24 24',
    paths: '<polygon points="5 3 19 12 5 21 5 3"/>',
  },
  warning: {
    viewBox: '0 0 24 24',
    paths: '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    strokeWidth: 2,
  },
  settings: {
    viewBox: '0 0 24 24',
    paths: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
  },
  spinner: {
    viewBox: '0 0 24 24',
    paths: '<path d="M21 12a9 9 0 1 1-6.219-8.56"/>',
    strokeWidth: 2.5,
  },
  send: {
    viewBox: '0 0 24 24',
    paths: '<line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>',
  },
  chat: {
    viewBox: '0 0 24 24',
    paths: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  },
  user: {
    viewBox: '0 0 24 24',
    paths: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  },
  check: {
    viewBox: '0 0 24 24',
    paths: '<polyline points="20 6 9 17 4 12"/>',
  },
  copy: {
    viewBox: '0 0 24 24',
    paths: '<rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
  },
}

export default {
  name: 'AppIcon',
  props: {
    name: { type: String, required: true },
    size: { type: [Number, String], default: 20 },
    spin: { type: Boolean, default: false },
  },
  computed: {
    icon() {
      return icons[this.name] || icons.warning
    },
  },
}
</script>

<style scoped>
.app-icon {
  display: inline-block;
  vertical-align: middle;
  flex-shrink: 0;
}

.app-icon--spin {
  animation: icon-spin 0.8s linear infinite;
}

@keyframes icon-spin {
  to { transform: rotate(360deg); }
}
</style>
