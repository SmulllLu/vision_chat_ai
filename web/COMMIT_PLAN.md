# Vision Chat AI — 前端细粒度提交方案

> 每个提交是一个独立、可回滚的逻辑单元，遵循
> `type(scope): 中文简述` 格式。

---

## 提交总览

| # | 类型 | 范围 | 说明 | 涉及文件数 |
|---|------|------|------|-----------|
| 1 | chore | web | 安装依赖 + 配置代理 | 3 |
| 2 | style | styles | 设计系统 CSS 变量 | 1 |
| 3 | style | styles | 全局重置与基础样式 | 1 |
| 4 | style | styles | 关键帧动画定义 | 1 |
| 5 | feat | router | 路由配置 | 1 |
| 6 | refactor | app | 替换脚手架为布局框架 | 2 |
| 7 | feat | components | 顶部导航栏 HeaderBar | 1 |
| 8 | feat | services | 摄像头管理 CameraManager | 1 |
| 9 | feat | services | 麦克风录音 MicRecorder | 1 |
| 10 | feat | services | TTS 音频播放 AudioPlayer | 1 |
| 11 | feat | api | axios 实例 + 拦截器 | 1 |
| 12 | feat | api | 聊天 SSE 流式读取 | 1 |
| 13 | feat | api | ASR / TTS / Vision API | 1 |
| 14 | feat | components | 消息气泡 ChatMessage | 1 |
| 15 | feat | components | TTS 播放按钮 AudioPlayer | 1 |
| 16 | feat | components | 录音按钮 AudioRecorder | 1 |
| 17 | feat | components | 文本输入框 ChatInput | 1 |
| 18 | feat | components | 费用展示 CostDisplay | 1 |
| 19 | feat | components | 摄像头面板 CameraPanel | 1 |
| 20 | feat | components | 消息列表容器 ChatMessages | 1 |
| 21 | feat | views | 主聊天页 ChatView | 1 |
| 22 | feat | views | 设置页 SettingsView | 1 |
| 23 | chore | web | 清理脚手架残留 + 更新标题 | 3 |

---

## 详细提交内容

### 提交 1 — chore(web): 安装 vue-router@3、axios 并配置开发代理

```
文件:
  M  package.json          — 新增 vue-router@3, axios 依赖
  M  package-lock.json     — lockfile 更新
  M  vue.config.js         — 添加 devServer.proxy: /api, /health → localhost:8000

说明:
  仅安装运行时依赖和配置开发代理，不涉及任何业务代码。
  开发时代理确保前端 localhost:8080 的 API 请求自动转发到后端 localhost:8000。
```

### 提交 2 — style(styles): 添加 CSS 设计令牌（variables.css）

```
文件:
  A  src/styles/variables.css   — :root 级别的 CSS 自定义属性

包含:
  - 颜色系统: 背景色阶、边框色阶、文字色阶
  - 主题色: 蓝紫 accent、绿/红/黄语义色
  - 排版: 字体族、字号（11-28px）、字重、行高
  - 间距: 4px 基准（4-64px）
  - 圆角: 6/8/12/16/9999px
  - 阴影: sm/md/lg/glow
  - z-index: panel/dropdown/modal/toast/tooltip
  - 布局: header-height(52px), camera-width(360px)
```

### 提交 3 — style(styles): 添加全局重置与基础样式（base.css）

```
文件:
  A  src/styles/base.css

包含:
  - box-sizing: border-box 全局重置
  - html/body 100% 高度、禁止溢出滚动
  - a/button/input/textarea 基础样式
  - focus-visible 无障碍轮廓
  - ::selection 选中文本颜色
  - 自定义滚动条样式（6px 暗色）
  - .sr-only 无障碍工具类
```

### 提交 4 — style(styles): 添加关键帧动画定义（animations.css）

```
文件:
  A  src/styles/animations.css

包含:
  - blink           — 流式文本光标闪烁
  - pulse-ring      — 录音脉冲环
  - record-pulse    — 录音按钮辉光
  - spin            — 加载旋转
  - fade-in-up      — 消息淡入上滑
  - fade-in         — 通用淡入
  - slide-up        — 底部元素滑入
  - skeleton-pulse  — 骨架屏脉动
  - status-pulse    — 状态指示器脉动
```

### 提交 5 — feat(router): 添加 Vue Router 路由配置

```
文件:
  A  src/router/index.js

内容:
  - / → ChatView（直接引入，首屏加载）
  - /settings → SettingsView（动态 import，代码分割）
  - mode: 'hash'（兼容静态部署）
```

### 提交 6 — refactor(app): 替换脚手架为应用布局框架

```
文件:
  M  src/App.vue    — 替换默认内容为 HeaderBar + router-view 布局
  M  src/main.js    — 添加 router 引入 + 全局 CSS 导入

移除:
  - import HelloWorld
  - 脚手架示例代码

新增:
  - import './styles/variables.css'
  - import './styles/base.css'
  - import './styles/animations.css'
  - 挂载 router 实例
  - 全高度 flex 布局（100vh）
```

### 提交 7 — feat(components): 添加顶部导航栏 HeaderBar

```
文件:
  A  src/components/HeaderBar.vue

功能:
  - 固定顶部、52px 高度
  - 左侧: 👁️ Vision Chat AI 品牌名（链接回首页）
  - 右侧: ⚙️ Settings 导航链接
  - 毛玻璃效果（backdrop-filter: blur）
  - 渐变背景 + 底部边框
  - 活跃路由高亮（accent 色）

状态:
  - 默认: 文字 secondary 色
  - hover: 文字 primary 色 + 背景 tertiary
  - active: 文字 accent 色 + accent 浅色背景
```

### 提交 8 — feat(services): 添加摄像头管理类 CameraManager

```
文件:
  A  src/services/camera.js

API:
  start(videoElement, constraints?) — 打开摄像头绑定到 <video>
  stop()                            — 关闭摄像头释放资源
  captureFrame()                    — Canvas 截图 → JPEG base64 (640x480, q=0.85)
  startCapture(intervalMs)          — 定时截图，存入帧缓冲区
  stopCapture()                     — 停止定时截图
  pause() / resume()                — 暂停/恢复帧捕获
  getFrames()                       — 返回当前缓存帧（最多 10 帧，FIFO）
  clearFrames()                     — 清空帧缓冲
  isActive() / isPaused() / hasStream()

关键实现:
  - 离屏 Canvas 绘制 + toDataURL
  - base64 自动去掉 data URL 前缀
  - FIFO 环形缓冲区，最多 10 帧
```

### 提交 9 — feat(services): 添加麦克风录音类 MicRecorder

```
文件:
  A  src/services/audioRecorder.js

API:
  start()                           — 开始录音（16kHz 单声道，回声消除+降噪）
  stop()                            — 停止录音 → Promise<{audioBase64, duration, mimeType}>
  cancel()                          — 取消录音（不返回数据）
  isRecording()

关键实现:
  - MediaRecorder API（优先 WebM Opus 编码）
  - getUserMedia 权限请求
  - Blob → ArrayBuffer → base64 转换
  - 录音时长计算
```

### 提交 10 — feat(services): 添加 TTS 音频播放类 AudioPlayer

```
文件:
  A  src/services/audioPlayer.js

API:
  play(audioBase64, mimeType)       — 解码 base64 → AudioBuffer → 播放
  stop()                            — 停止当前播放
  isPlaying()
  onEnded(callback)                 — 播放结束回调

关键实现:
  - Web Audio API (AudioContext + BufferSource)
  - 惰性创建 AudioContext（浏览器自动播放策略）
  - 暂停状态自动 resume
  - base64 → ArrayBuffer → AudioBuffer 解码链
```

### 提交 11 — feat(api): 添加 axios 实例与拦截器

```
文件:
  A  src/api/index.js

内容:
  - baseURL: '/api/v1'
  - timeout: 60s
  - 请求头: Content-Type: application/json
  - 响应拦截器: 统一错误格式化为 Error(message)
```

### 提交 12 — feat(api): 添加聊天 SSE 流式读取

```
文件:
  A  src/api/chat.js

API:
  sendChatMessage(messages, imagesBase64?)     — 非流式 POST /chat
  streamChat(messages, imagesBase64?, opts?)   — 异步生成器，逐块 yield delta
  streamChatWithCallback(...)                   — 回调式封装（onChunk/onDone/onError）

关键实现:
  - fetch + ReadableStream.getReader()（EventSource 不支持 POST）
  - TextDecoder 流式解码
  - SSE 协议解析: "data: ...\n\n" 分行处理
  - 识别 "data: [DONE]" 结束标记
  - AbortController signal 支持取消
```

### 提交 13 — feat(api): 添加 ASR / TTS / Vision API 封装

```
文件:
  A  src/api/asr.js     — POST /asr   { audio_base64, format } → { text, confidence }
  A  src/api/tts.js     — POST /tts   { text, voice, format }   → { audio_base64, format }
  A  src/api/vision.js  — POST /vision { images_base64, prompt } → { description, usage }

说明:
  均为 axios 实例的薄封装，返回 Promise。
```

### 提交 14 — feat(components): 添加消息气泡 ChatMessage

```
文件:
  A  src/components/ChatMessage.vue

Props:
  message: { id, role, content, isStreaming, audioBase64?, timestamp }

功能:
  - user 消息: 右对齐，accent-muted 背景
  - AI 消息: 左对齐，bg-tertiary 背景
  - 流式光标: isStreaming 时显示闪烁 ▎（blink 动画）
  - 时间戳: 底部显示，xs 字号 tertiary 色
  - 消息入场动画: fade-in-up 200ms
  - 最大宽度 85%
  - 气泡圆角不对称（模拟聊天气泡）

内嵌组件:
  - AudioPlayer（每条 AI 消息可播放 TTS）
```

### 提交 15 — feat(components): 添加 TTS 播放按钮 AudioPlayer

```
文件:
  A  src/components/AudioPlayer.vue

Props:
  messageId, text, audioBase64?

功能:
  - 内联小按钮 24x24
  - 三种状态: idle(▶), loading(⟳), playing(⏹)
  - loading 时旋转动画
  - 点击触发播放/停止
  - 通过 $root.$emit('tts-request') 请求父组件获取 TTS 音频
```

### 提交 16 — feat(components): 添加录音按钮 AudioRecorder

```
文件:
  A  src/components/AudioRecorder.vue

Props:
  disabled: Boolean

功能:
  - 圆形按钮 44x44（🎤 图标）
  - 按下开始录制（mousedown/touchstart）
  - 松开停止录制（mouseup/touchend）
  - 录制中: 红色辉光 + 脉冲环动画
  - 处理中: 旋转加载动画
  - 通过 $root.$emit 发送 recording-start / recording-end

事件流:
  mousedown → MicRecorder.start() → 动画开始
  mouseup   → MicRecorder.stop() → emit('recording-end', audioBase64)
                                   → 等待 ASR 结果
                                   → emit('asr-result', text)
```

### 提交 17 — feat(components): 添加文本输入框 ChatInput

```
文件:
  A  src/components/ChatInput.vue

Props:
  disabled: Boolean
  asrText: String（ASR 识别结果回填）

功能:
  - textarea 输入框
  - 自动撑高（40px ~ 120px）
  - Enter 发送 / Shift+Enter 换行
  - 发送按钮: accent 色，禁用态半透明
  - 发送时 emit('send', text)
  - 流式中或空内容时禁用发送
  - focus 状态: border-focus + accent glow

嵌入组件:
  - AudioRecorder（左侧录音按钮）
```

### 提交 18 — feat(components): 添加费用展示 CostDisplay

```
文件:
  A  src/components/CostDisplay.vue

Props:
  tokens: { prompt: Number, completion: Number }
  cost: Number

显示:
  Tokens: 1,234 ↑ 567 ↓  |  Cost: ¥0.005
  - 等宽字体，xs 字号
  - 费用高亮显示（accent-muted 背景 + 圆角）
  - 底部固定，上边框分隔
  - slide-up 入场动画
```

### 提交 19 — feat(components): 添加摄像头面板 CameraPanel

```
文件:
  A  src/components/CameraPanel.vue

Props:
  cameraManager: CameraManager 实例
  isActive: Boolean
  frameCount: Number

5 种状态:
  off:      "📷 点击启动摄像头" + 大按钮
  loading:  旋转加载动画
  active:   <video> 实时预览 + 🟢 Live + 帧数
  paused:   冻结最后一帧 + 🟡 Paused
  error:    🔴 摄像头不可用 + 重试按钮

功能:
  - 360px 固定宽度
  - 4:3 视频容器
  - 暂停/恢复切换按钮
  - 状态指示器（圆点 + 动画）
  - emit('toggle-camera') / emit('toggle-pause')
```

### 提交 20 — feat(components): 添加消息列表容器 ChatMessages

```
文件:
  A  src/components/ChatMessages.vue

Props:
  messages: Array
  isStreaming: Boolean

功能:
  - 可滚动消息列表（flex: 1, overflow-y: auto）
  - 渲染 ChatMessage 列表
  - 自动滚到底部（新消息/流式更新时）
  - 用户上滑时显示"回到底部"FAB 按钮（36px 圆形）
  - 空状态: 居中引导文字 "开始对话..."
  - 自定义滚动条
```

### 提交 21 — feat(views): 添加主聊天页 ChatView

```
文件:
  A  src/views/ChatView.vue

作为根状态持有者，管理:
  state:
    messages[]      — 对话消息列表
    frames[]        — 摄像头帧缓存
    totalTokens     — 累计 token {prompt, completion}
    estimatedCost   — 预估费用 CNY
    isStreaming     — 是否正在流式输出
    abortController — 取消流式请求

  事件监听 (mounted):
    send-message      — 发起 SSE 流式对话
    recording-end     — 调用 ASR API → 回填输入框
    tts-request       — 调用 TTS API → 回传音频
    camera-toggle     — 启停 CameraManager
    camera-pause      — 暂停/恢复帧捕获

  关键逻辑:
    - 组装 messages + images_base64 → POST /chat/stream
    - 逐 chunk 追加到 messages 最后一条 AI 消息的 content
    - stream-end 时提取 usage 更新 totalTokens + estimatedCost
    - 新消息发送时 abort 上一个流式请求

布局:
  两栏 flex: CameraPanel (360px) | ChatMessages + ChatInput + CostDisplay
```

### 提交 22 — feat(views): 添加设置页 SettingsView

```
文件:
  A  src/views/SettingsView.vue

布局:
  - 居中卡片式表单，最大宽度 680px
  - 顶部: "← 返回对话" 链接

配置分区:
  API 配置:
    - API Base URL（默认 http://localhost:8000）
    - 模型名称（默认 qwen-plus）

  摄像头设置:
    - 捕获间隔（默认 2s）
    - 最大帧数（默认 10）
    - 帧宽度（默认 640）
    - 帧高度（默认 480）

  音频设置:
    - 采样率（默认 16000 Hz）

操作:
  [保存设置] — 保存到 localStorage
  [恢复默认] — 重置所有字段为默认值

特性:
  - 表单字段 focus 时边框高亮
  - 保存成功提示
  - 设置跨会话持久化（localStorage key: vision-chat-ai-settings）
```

### 提交 23 — chore(web): 清理脚手架残留并更新页面标题

```
文件:
  D  src/components/HelloWorld.vue  — 删除脚手架示例组件
  D  src/assets/logo.png            — 删除脚手架 logo
  M  public/index.html              — <title> 改为 "Vision Chat AI"

说明:
  移除 Vue CLI 脚手架默认内容，项目清洁收尾。
```

---

## 依赖关系图

```
 1: deps+config
    ↓
 2: variables ← 3: base ← 4: animations
    ↓
 5: router ──→ 6: App+main.js
    ↓              ↓
    7: HeaderBar ←─┘
    ↓
 8: CameraManager
 9: MicRecorder         (三者平级，无互相依赖)
10: AudioPlayer
    ↓
11: api/index.js ← 12: chat.js ← 13: asr/tts/vision
    ↓                    ↓
14: ChatMessage ← 15: AudioPlayer
    ↓
16: AudioRecorder → 17: ChatInput
    ↓
18: CostDisplay
19: CameraPanel
    ↓
20: ChatMessages
    ↓
21: ChatView ← 22: SettingsView (懒加载)
    ↓
23: cleanup
```

---

## 执行顺序

```
提交 1   → 立即可提
提交 2-4 → 连续提交（纯 CSS，不依赖任何 JS）
提交 5-7 → 连续提交（路由 + 框架，依赖 CSS 已就位）
提交 8-10 → 连续提交（纯 JS 类，无 Vue 依赖）
提交 11-13 → 连续提交（依赖 axios 已安装）
提交 14-19 → 连续提交（独立组件，依赖 services + api）
提交 20 → 依赖 14
提交 21 → 依赖 17/19/20（聚合所有组件）
提交 22 → 独立（懒加载页面）
提交 23 → 最后
```

---

## 变更统计（预估）

| 类别 | 新增 | 修改 | 删除 | 合计 |
|------|------|------|------|------|
| 配置文件 | 0 | 3 | 0 | 3 |
| CSS | 3 | 0 | 0 | 3 |
| JS 服务类 | 3 | 0 | 0 | 3 |
| API 层 | 5 | 0 | 0 | 5 |
| Vue 组件 | 10 | 1 | 1 | 12 |
| Vue 视图 | 2 | 0 | 0 | 2 |
| 路由 | 1 | 0 | 0 | 1 |
| **总计** | **24** | **4** | **1** | **29** |
