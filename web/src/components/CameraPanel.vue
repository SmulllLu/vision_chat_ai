<template>
  <div class="camera-panel">
    <!-- 顶部标题栏 -->
    <div class="camera-header">
      <h3 class="camera-title">📷 摄像头</h3>
      <button
        v-if="state === 'active' || state === 'paused'"
        class="camera-toggle-btn"
        :title="isPaused ? '恢复捕获' : '暂停捕获'"
        @click="$emit('toggle-pause')"
      >
        {{ isPaused ? '▶️' : '⏸️' }}
      </button>
    </div>

    <!-- 视频区域 -->
    <div class="camera-viewport">
      <!-- Off 状态 -->
      <div v-if="state === 'off'" class="camera-placeholder" @click="$emit('toggle-camera')">
        <span class="placeholder-icon">📷</span>
        <p class="placeholder-text">点击启动摄像头</p>
      </div>

      <!-- Loading 状态 -->
      <div v-else-if="state === 'loading'" class="camera-placeholder">
        <span class="spinner"></span>
        <p class="placeholder-text">正在打开摄像头...</p>
      </div>

      <!-- Error 状态 -->
      <div v-else-if="state === 'error'" class="camera-placeholder camera-placeholder--error">
        <span class="placeholder-icon">⚠️</span>
        <p class="placeholder-text error-text">{{ errorMessage }}</p>
        <button class="retry-btn" @click="$emit('toggle-camera')">重试</button>
      </div>

      <!-- Active / Paused: 显示 video -->
      <div v-show="state === 'active' || state === 'paused'" class="camera-video-wrapper">
        <video
          ref="videoEl"
          class="camera-video"
          autoplay
          playsinline
          muted
        ></video>
        <!-- Paused 遮罩 -->
        <div v-if="state === 'paused'" class="paused-overlay">
          <span class="paused-icon">⏸️</span>
          <span class="paused-text">已暂停</span>
        </div>
      </div>
    </div>

    <!-- 底部状态栏 -->
    <div class="camera-status" v-if="state === 'active' || state === 'paused'">
      <span
        class="status-dot"
        :class="{
          'status-dot--active': state === 'active',
          'status-dot--paused': state === 'paused',
        }"
      ></span>
      <span class="status-text" v-if="state === 'active'">
        Live · {{ frameCount }} 帧
      </span>
      <span class="status-text" v-else>
        已暂停 · {{ frameCount }} 帧
      </span>
      <button
        class="stop-btn"
        @click="$emit('toggle-camera')"
        title="关闭摄像头"
      >
        ⏹ 关闭
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CameraPanel',
  props: {
    state: {
      type: String,
      default: 'off',
      validator: (v) => ['off', 'loading', 'active', 'paused', 'error'].includes(v),
    },
    errorMessage: { type: String, default: '摄像头不可用' },
    frameCount: { type: Number, default: 0 },
    isPaused: { type: Boolean, default: false },
  },
  mounted() {
    // 将 video 元素的引用暴露给父组件（CameraManager 需要绑定）
    this.$emit('video-ready', this.$refs.videoEl)
  },
}
</script>

<style scoped>
.camera-panel {
  display: flex;
  flex-direction: column;
  width: var(--camera-width);
  min-width: var(--camera-width);
  background: var(--bg-secondary);
  border-right: 1px solid var(--border-primary);
  overflow: hidden;
}

.camera-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--border-subtle);
}

.camera-title {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--text-secondary);
  letter-spacing: var(--letter-spacing-wide);
}

.camera-toggle-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-md);
  background: var(--bg-tertiary);
  border: 1px solid var(--border-primary);
  cursor: pointer;
  font-size: 14px;
  transition: all 150ms ease;
}

.camera-toggle-btn:hover {
  background: var(--bg-elevated);
  border-color: var(--border-focus);
}

/* ---- 视频视口 ---- */
.camera-viewport {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-4);
  min-height: 0;
}

.camera-video-wrapper {
  position: relative;
  width: 100%;
  aspect-ratio: 4 / 3;
  border-radius: var(--radius-md);
  overflow: hidden;
  background: #000;
}

.camera-video {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.paused-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  background: rgba(0, 0, 0, 0.6);
  color: var(--yellow-primary);
}

.paused-icon {
  font-size: 32px;
}

.paused-text {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
}

/* ---- 占位状态 ---- */
.camera-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  width: 100%;
  aspect-ratio: 4 / 3;
  border-radius: var(--radius-md);
  border: 2px dashed var(--border-primary);
  cursor: pointer;
  transition: all 150ms ease;
  color: var(--text-tertiary);
}

.camera-placeholder:hover {
  border-color: var(--accent-primary);
  background: var(--accent-muted);
  color: var(--accent-primary);
}

.camera-placeholder--error {
  cursor: default;
  border-color: var(--red-primary);
  color: var(--red-primary);
}

.camera-placeholder--error:hover {
  border-color: var(--red-primary);
  background: var(--red-muted);
  color: var(--red-primary);
}

.placeholder-icon {
  font-size: 48px;
  line-height: 1;
}

.placeholder-text {
  font-size: var(--font-size-sm);
  text-align: center;
}

.error-text {
  color: var(--text-secondary);
  max-width: 240px;
  text-align: center;
}

.retry-btn {
  padding: var(--space-2) var(--space-4);
  background: var(--red-primary);
  color: #fff;
  border: none;
  border-radius: var(--radius-md);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  cursor: pointer;
  transition: opacity 150ms ease;
}

.retry-btn:hover {
  opacity: 0.85;
}

/* ---- 旋转加载 ---- */
.spinner {
  width: 36px;
  height: 36px;
  border: 3px solid var(--border-primary);
  border-top-color: var(--accent-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* ---- 状态栏 ---- */
.camera-status {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-4);
  border-top: 1px solid var(--border-subtle);
  background: var(--bg-secondary);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: var(--radius-full);
  background: var(--text-tertiary);
  flex-shrink: 0;
}

.status-dot--active {
  background: var(--green-primary);
  box-shadow: 0 0 6px var(--green-glow);
  animation: status-pulse 3s ease infinite;
}

.status-dot--paused {
  background: var(--yellow-primary);
}

.status-text {
  font-size: var(--font-size-xs);
  font-family: var(--font-mono);
  color: var(--text-tertiary);
  flex: 1;
}

.stop-btn {
  padding: var(--space-1) var(--space-2);
  background: transparent;
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
  color: var(--text-tertiary);
  font-size: var(--font-size-xs);
  font-family: var(--font-mono);
  cursor: pointer;
  transition: all 150ms ease;
  white-space: nowrap;
}

.stop-btn:hover {
  border-color: var(--red-primary);
  color: var(--red-primary);
}
</style>
