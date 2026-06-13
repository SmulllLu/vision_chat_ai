<template>
  <div class="settings-page">
    <div class="settings-scroll">
      <div class="settings-container">
        <!-- 返回链接 -->
        <router-link to="/" class="back-link">← 返回对话</router-link>

        <h1 class="page-title">设置</h1>

        <!-- API 配置 -->
        <section class="settings-card">
          <h2 class="card-title">API 配置</h2>

          <div class="form-group">
            <label class="form-label" for="apiBaseUrl">API Base URL</label>
            <input
              id="apiBaseUrl"
              v-model="form.apiBaseUrl"
              type="text"
              class="form-input"
              placeholder="http://localhost:8000"
            />
          </div>

          <div class="form-group">
            <label class="form-label" for="modelName">模型名称</label>
            <input
              id="modelName"
              v-model="form.modelName"
              type="text"
              class="form-input"
              placeholder="qwen-plus"
            />
          </div>
        </section>

        <!-- 摄像头设置 -->
        <section class="settings-card">
          <h2 class="card-title">摄像头设置</h2>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label" for="frameInterval">捕获间隔 (秒)</label>
              <input
                id="frameInterval"
                v-model.number="form.frameInterval"
                type="number"
                class="form-input"
                min="0.5"
                max="10"
                step="0.5"
              />
            </div>

            <div class="form-group">
              <label class="form-label" for="maxFrames">最大帧数</label>
              <input
                id="maxFrames"
                v-model.number="form.maxFrames"
                type="number"
                class="form-input"
                min="1"
                max="20"
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label" for="frameWidth">帧宽度 (px)</label>
              <input
                id="frameWidth"
                v-model.number="form.frameWidth"
                type="number"
                class="form-input"
                min="320"
                max="1920"
                step="16"
              />
            </div>

            <div class="form-group">
              <label class="form-label" for="frameHeight">帧高度 (px)</label>
              <input
                id="frameHeight"
                v-model.number="form.frameHeight"
                type="number"
                class="form-input"
                min="240"
                max="1080"
                step="16"
              />
            </div>
          </div>
        </section>

        <!-- 音频设置 -->
        <section class="settings-card">
          <h2 class="card-title">音频设置</h2>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label" for="sampleRate">采样率 (Hz)</label>
              <select id="sampleRate" v-model.number="form.sampleRate" class="form-input">
                <option :value="8000">8000</option>
                <option :value="16000">16000</option>
                <option :value="44100">44100</option>
                <option :value="48000">48000</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label" for="ttsVoice">TTS 音色</label>
              <input
                id="ttsVoice"
                v-model="form.ttsVoice"
                type="text"
                class="form-input"
                placeholder="default"
              />
            </div>
          </div>
        </section>

        <!-- 操作按钮 -->
        <div class="settings-actions">
          <button class="btn btn--primary" @click="saveSettings">
            💾 保存设置
          </button>
          <button class="btn btn--ghost" @click="resetDefaults">
            🔄 恢复默认
          </button>
        </div>

        <!-- 保存提示 -->
        <transition name="toast">
          <div v-if="showToast" class="toast" :class="toastType">
            {{ toastMessage }}
          </div>
        </transition>
      </div>
    </div>
  </div>
</template>

<script>
const DEFAULTS = {
  apiBaseUrl: 'http://localhost:8000',
  modelName: 'qwen-plus',
  frameInterval: 2,
  maxFrames: 10,
  frameWidth: 640,
  frameHeight: 480,
  sampleRate: 16000,
  ttsVoice: 'default',
}

const STORAGE_KEY = 'vision-chat-ai-settings'

export default {
  name: 'SettingsView',

  data() {
    return {
      form: { ...DEFAULTS },
      showToast: false,
      toastMessage: '',
      toastType: 'toast--success',
      toastTimer: null,
    }
  },

  created() {
    this.loadSettings()
  },

  beforeDestroy() {
    if (this.toastTimer) {
      clearTimeout(this.toastTimer)
    }
  },

  methods: {
    loadSettings() {
      try {
        const raw = localStorage.getItem(STORAGE_KEY)
        if (raw) {
          const saved = JSON.parse(raw)
          this.form = { ...DEFAULTS, ...saved }
        }
      } catch {
        this.form = { ...DEFAULTS }
      }
    },

    saveSettings() {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(this.form))
        this.showToastMessage('设置已保存 ✓', 'toast--success')
      } catch (err) {
        console.error('Failed to save settings:', err)
        this.showToastMessage('保存失败，请重试', 'toast--error')
      }
    },

    resetDefaults() {
      this.form = { ...DEFAULTS }
      this.showToastMessage('已恢复默认设置', 'toast--success')
    },

    showToastMessage(message, type) {
      if (this.toastTimer) {
        clearTimeout(this.toastTimer)
      }
      this.toastMessage = message
      this.toastType = type
      this.showToast = true
      this.toastTimer = setTimeout(() => {
        this.showToast = false
      }, 2500)
    },
  },
}
</script>

<style scoped>
.settings-page {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.settings-scroll {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-8) var(--space-6);
}

.settings-container {
  max-width: 680px;
  margin: 0 auto;
}

/* ---- 返回链接 ---- */
.back-link {
  display: inline-block;
  color: var(--text-secondary);
  font-size: var(--font-size-sm);
  margin-bottom: var(--space-4);
  transition: color 150ms ease;
}

.back-link:hover {
  color: var(--text-primary);
  text-decoration: none;
}

/* ---- 标题 ---- */
.page-title {
  font-size: var(--font-size-3xl);
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  margin-bottom: var(--space-8);
  letter-spacing: var(--letter-spacing-tight);
}

/* ---- 卡片 ---- */
.settings-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  margin-bottom: var(--space-6);
}

.card-title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary);
  margin-bottom: var(--space-5);
}

/* ---- 表单 ---- */
.form-group {
  flex: 1;
  min-width: 0;
  margin-bottom: var(--space-4);
}

.form-label {
  display: block;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--text-secondary);
  margin-bottom: var(--space-1);
}

.form-input {
  display: block;
  width: 100%;
  padding: var(--space-2) var(--space-3);
  background: var(--bg-tertiary);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: var(--font-size-base);
  font-family: inherit;
  outline: none;
  transition: border-color 150ms ease, box-shadow 150ms ease;
}

.form-input:focus {
  border-color: var(--border-focus);
  box-shadow: 0 0 0 2px var(--accent-muted);
}

.form-input::placeholder {
  color: var(--text-tertiary);
}

select.form-input {
  cursor: pointer;
  appearance: auto;
}

.form-row {
  display: flex;
  gap: var(--space-4);
}

/* ---- 按钮 ---- */
.settings-actions {
  display: flex;
  gap: var(--space-4);
  margin-top: var(--space-2);
}

.btn {
  padding: var(--space-3) var(--space-6);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  cursor: pointer;
  transition: all 150ms ease;
}

.btn--primary {
  background: var(--accent-primary);
  color: #fff;
}

.btn--primary:hover {
  background: var(--accent-hover);
}

.btn--ghost {
  background: transparent;
  color: var(--text-secondary);
  border: 1px solid var(--border-primary);
}

.btn--ghost:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

/* ---- Toast ---- */
.toast {
  position: fixed;
  bottom: var(--space-8);
  left: 50%;
  transform: translateX(-50%);
  padding: var(--space-3) var(--space-6);
  border-radius: var(--radius-md);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  z-index: var(--z-toast);
  box-shadow: var(--shadow-lg);
}

.toast--success {
  background: var(--green-primary);
  color: #fff;
}

.toast--error {
  background: var(--red-primary);
  color: #fff;
}

.toast-enter-active,
.toast-leave-active {
  transition: opacity 250ms ease, transform 250ms ease;
}

.toast-enter,
.toast-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(12px);
}
</style>
