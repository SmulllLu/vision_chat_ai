# Vision Chat AI — 完整设计方案

> 七牛云暑期训练营第四期课题一：AI 视觉对话助手

---

## 1. 项目概述

### 1.1 项目名称

Vision Chat AI — 多模态 AI 视觉对话助手

### 1.2 项目背景

开发一款与 AI 对话的应用。要求：打开摄像头与麦克风，让 AI 能够看到摄像头中的视频内容、听到用户说的话，并给予恰当的回应。需综合考虑视觉内容的理解准确性、语音交互的自然度与流畅性，以及端云协同的成本控制策略。

### 1.3 核心目标

| 目标 | 描述 |
|------|------|
| 视觉理解 | 接收摄像头视频帧，AI 识别并描述画面内容 |
| 语音识别 | 麦克风采集的音频实时转写为文本 |
| 语音合成 | AI 的文本回复转换为自然语音播放 |
| 多模态对话 | 结合视觉+听觉上下文进行智能对话 |
| 成本可控 | 国产模型方案，单次对话成本 ≈ ¥0.005 |

### 1.4 用户故事

#### 计划实现 vs 最终实现

| ID | 用户故事 | 计划 | 最终 |
|----|----------|------|------|
| US-01 | 作为用户，我打开页面后能看到摄像头的实时预览画面 | ✅ | 待实现 |
| US-02 | 作为用户，系统会定期从我的摄像头捕获画面帧并发送给 AI 分析 | ✅ | 待实现 |
| US-03 | 作为用户，我可以通过键盘输入文字与 AI 进行对话 | ✅ | 待实现 |
| US-04 | 作为用户，AI 在回复时会结合摄像头看到的画面内容 | ✅ | 待实现 |
| US-05 | 作为用户，AI 的回复能够逐字显示（流式输出），不用等完整回复 | ✅ | 待实现 |
| US-06 | 作为用户，我可以按下录音按钮说话，系统自动将语音转为文字并填入输入框 | ✅ | 待实现 |
| US-07 | 作为用户，我可以点击播放按钮，让 AI 的文字回复通过语音朗读出来 | ✅ | 待实现 |
| US-08 | 作为用户，我能实时看到当前对话消耗的 token 数和费用 | ✅ | 待实现 |
| US-09 | 作为用户，我可以在设置页面修改 API 地址和模型参数 | ✅ | 待实现 |
| US-10 | 作为用户，系统能自动检测我是否说完话，说完后自动发送 ASR 结果 | ✅ | 延期 |
| US-11 | 作为用户，刷新页面后对话历史不会丢失 | ✅ | 延期 |
| US-12 | 作为用户，我可以暂停/恢复摄像头画面的捕获 | ✅ | 延期 |

### 1.5 成本控制策略

#### 已采纳

| ID | 策略 | 原理 | 效果 |
|----|------|------|------|
| C-01 | **帧压缩** | 客户端将摄像头帧缩放至 640x480，JPEG 质量 85%，再 base64 传后端 | 每帧体积从 ~2MB 降至 ~50KB，视觉 token 大幅减少 |
| C-02 | **帧采样间隔** | 每 2 秒捕获一帧，而非每帧发送 | 1 分钟对话仅 30 帧，而非 1800 帧 |
| C-03 | **最大帧数限制** | 单次请求最多携带 10 帧 | 防止极端场景下 token 爆炸 |
| C-04 | **Vision→文本→LLM 管线** | 图片先经由 Vision API 分析为文字描述，再将描述传入 LLM | 避免将图片直接传给 LLM 产生的高额 token 费用 |
| C-05 | **国产模型优先** | Qwen 3.7 Plus（阿里云百炼）+ 百度 ASR + Qwen3-TTS | 相比 OpenAI，成本降低约 80 倍（¥0.005 vs ¥0.39/次） |
| C-06 | **流式输出 + 可取消** | SSE 流式返回，用户可中途取消不满意回复 | 避免浪费已完成但不满意的回复 |
| C-07 | **会话级 token/费用追踪** | 前端实时展示累计 token 数和预估费用（CNY） | 用户随时了解消费情况，主动控制 |
| C-08 | **会话上限保护** | 后端配置 MAX_SESSION_TOKENS=100000, MAX_SESSION_COST_CNY=5.0 | 单次会话不会意外产生超额费用 |

#### 考虑但未采纳

| 策略 | 未采纳原因 |
|------|-----------|
| 响应缓存（缓存重复问题的回复） | 对话上下文高度动态（包含视觉内容），缓存命中率极低 |
| 图像变化检测（画面未变时不发送） | 增加前端计算开销，且静态画面也可能包含 AI 需要分析的信息 |
| 本地 VAD 预过滤 | 前后端 VAD 重复，增加客户端复杂度；当前推送录音模式已天然过滤静音 |
| 音频压缩再传输 | PCM 原始数据体积已在可接受范围（1 秒 ≈ 32KB），压缩性价比低 |
| 分级模型选择（简单问题用便宜模型） | 引入额外的分类决策开销，当前默认模型性价比已很高 |
| 用户日配额系统 | 项目定位为演示/开发阶段，增加配额管理复杂度，暂不需要 |

---

## 2. 系统架构

### 2.1 总体架构

```
┌──────────────────────────────────────────────────────────────────────┐
│                        Browser (Vue 2)                                │
│                                                                      │
│  ┌───────────┐  ┌────────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │ Camera    │  │ Mic         │  │ Chat     │  │ Audio Output     │  │
│  │ Manager   │  │ Recorder    │  │ Panel    │  │ (TTS Playback)   │  │
│  │           │  │             │  │          │  │                  │  │
│  │ getUser-  │  │ getUser-    │  │ Messages │  │ Web Audio API    │  │
│  │ Media +   │  │ Media +     │  │ + SSE    │  │ decode + play    │  │
│  │ Canvas    │  │ Media-      │  │ stream   │  │                  │  │
│  │ capture   │  │ Recorder    │  │ display  │  │                  │  │
│  └─────┬─────┘  └──────┬─────┘  └────┬─────┘  └────────┬─────────┘  │
│        │               │              │                 │            │
│        │  JPEG base64  │  PCM base64  │  text/audio     │            │
│        ▼               ▼              ▼                 ▲            │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │                    API Service (axios)                        │    │
│  │  POST /vision   POST /asr   POST /chat/stream   POST /tts   │    │
│  └──────────────────────────────────────────────────────────────┘    │
└────────────────────────────┬─────────────────────────────────────────┘
                             │  HTTP (JSON + SSE)
                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                                     │
│                                                                      │
│  Middleware: CORS → Logging → RateLimiter → CostTracker              │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │                     API Layer (Router)                         │    │
│  │  POST /api/v1/chat     POST /api/v1/chat/stream               │    │
│  │  POST /api/v1/vision   POST /api/v1/asr    POST /api/v1/tts  │    │
│  │  GET  /health                                                  │    │
│  ├──────────────────────────────────────────────────────────────┤    │
│  │                    Service Layer                                │    │
│  │  ChatService — Vision analysis + LLM conversation orchestration│    │
│  ├──────────────────────────────────────────────────────────────┤    │
│  │                   Provider Layer (ABC)                          │    │
│  │  VisionProvider   ASRProvider   TTSProvider   LLMProvider     │    │
│  │       │               │             │             │           │    │
│  │  BailianVision   BaiduASR    BailianTTS   BailianLLM          │    │
│  │  MockVision      MockASR     MockTTS      MockLLM             │    │
│  ├──────────────────────────────────────────────────────────────┤    │
│  │  Core: config.py / deps.py / exceptions.py                     │    │
│  │  Models: chat.py / vision.py / asr.py / tts.py                │    │
│  │  Utils: frames.py / vad.py / cost.py                           │    │
│  └──────────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────────┘
```

### 2.2 核心设计原则

1. **Provider 抽象模式**：每个 AI 能力（视觉/ASR/TTS/LLM）都有抽象基类，通过工厂函数创建实例
2. **Mock 优先开发**：无需 API Key 即可开发和测试全套流程
3. **服务层编排**：ChatService 组合 Vision + LLM，隔离路由层与 Provider 层
4. **配置驱动**：`.env` 管理后端配置，前端运行时配置通过 Settings 页面管理
5. **端云协同**：计算密集型任务（图像分析、语音识别、LLM 推理）在云端，UI 交互和媒体采集在客户端

---

## 3. 技术选型

### 3.1 后端

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | >=3.11 | 运行环境 |
| FastAPI | >=0.115 | Web 框架 |
| Uvicorn | >=0.30 | ASGI 服务器 |
| Pydantic | >=2.0 | 数据验证 |
| pydantic-settings | >=2.0 | .env 配置管理 |
| httpx | >=0.27 | 异步 HTTP 客户端 |
| Pillow | >=10.0 | 图像处理 |
| numpy | >=1.26 | 数值计算 (VAD) |
| uv | — | 包管理 |

### 3.2 前端

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue | 2.6.x | 前端框架 |
| vue-router | 3.x | 单页路由 |
| axios | 1.x | HTTP 客户端（支持 SSE 流式读取） |
| Web Audio API | — | 音频采集与播放 |
| Canvas API | — | 摄像头帧捕获 |
| MediaRecorder API | — | 浏览器端音频录制 |

### 3.3 为什么选择这些前端技术

| 决策 | 理由 |
|------|------|
| **Vue 2 而非 Vue 3** | 项目脚手架已使用 Vue 2，无需升级 |
| **不引入 UI 组件库** | 减少依赖体积，自定义 CSS 满足需求 |
| **不引入 Vuex** | 单页应用状态简单，组件 props + EventBus 足矣 |
| **不引入 TypeScript** | 降低开发复杂度，Vue 2 + TS 配置繁琐 |
| **使用 axios 而非 fetch** | 生态成熟，拦截器/超时/取消请求支持好 |
| **MediaRecorder API** | 浏览器原生支持（Chrome/Firefox/Edge），无需引入第三方录音库 |
| **Canvas 帧捕获** | 比 video 截图更可靠，精确控制尺寸和质量 |

### 3.4 模型选型

| 能力 | 模型 | 平台 | 价格 |
|------|------|------|------|
| 视觉理解 | Qwen 3.7 Plus | 阿里云百炼 | ¥0.40 / ¥1.60 / 百万 tokens |
| 对话推理 | Qwen 3.7 Plus | 阿里云百炼 | 同上 |
| 语音合成 | Qwen3-TTS | 阿里云百炼 | 免费 100 万字符/月 |
| 语音识别 | 百度 ASR | 百度智能云 | 短语音免费 |

**成本对比:**

| 环节 | OpenAI | 国产方案 |
|------|--------|----------|
| Vision 5 帧 | ≈ ¥0.10 | ≈ ¥0.002 |
| LLM 对话 | ≈ ¥0.15 | ≈ ¥0.003 |
| ASR 1 分钟 | ≈ ¥0.04 | 免费 |
| TTS 500 字 | ≈ ¥0.10 | 免费 |
| **合计** | **≈ ¥0.39** | **≈ ¥0.005** |

---

## 4. 项目目录结构

```
vision_chat_ai/
├── Backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/v1/
│   │   │   ├── router.py
│   │   │   ├── chat.py
│   │   │   ├── vision.py
│   │   │   ├── asr.py
│   │   │   └── tts.py
│   │   ├── services/
│   │   │   └── chat.py
│   │   ├── providers/
│   │   │   ├── base.py
│   │   │   ├── mock.py
│   │   │   ├── __init__.py
│   │   │   ├── llm/bailian.py
│   │   │   ├── asr/baidu.py
│   │   │   └── tts/bailian.py
│   │   ├── models/
│   │   │   ├── chat.py
│   │   │   ├── vision.py
│   │   │   ├── asr.py
│   │   │   └── tts.py
│   │   ├── core/
│   │   │   ├── deps.py
│   │   │   └── exceptions.py
│   │   ├── middleware/
│   │   └── utils/
│   │       ├── frames.py
│   │       ├── vad.py
│   │       └── cost.py
│   ├── tests/
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── .env.example
│   ├── DESIGN.md
│   └── COMMIT_PLAN.md
│
├── web/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── main.js
│   │   ├── App.vue
│   │   ├── router/
│   │   │   └── index.js
│   │   ├── api/
│   │   │   ├── index.js          # axios instance + interceptors
│   │   │   ├── chat.js           # chat + chat/stream API
│   │   │   ├── vision.js         # vision API
│   │   │   ├── asr.js            # ASR API
│   │   │   └── tts.js            # TTS API
│   │   ├── services/
│   │   │   ├── camera.js         # CameraManager class
│   │   │   ├── audioRecorder.js  # MicRecorder class
│   │   │   └── audioPlayer.js    # TTS audio playback
│   │   ├── views/
│   │   │   ├── ChatView.vue      # main chat page
│   │   │   └── SettingsView.vue  # settings page
│   │   ├── components/
│   │   │   ├── CameraPanel.vue
│   │   │   ├── ChatMessages.vue
│   │   │   ├── ChatInput.vue
│   │   │   ├── AudioRecorder.vue
│   │   │   ├── AudioPlayer.vue
│   │   │   └── CostDisplay.vue
│   │   └── assets/
│   ├── package.json
│   ├── vue.config.js
│   └── babel.config.js
│
└── README.md
```

---

## 5. 后端详细设计

（保持原有的后端设计内容，略去重复）

### 5.1 配置模块

`app/config.py` — `Settings` 类使用 `pydantic-settings.BaseSettings`，从 `.env` 自动加载。

支柱配置项包括：服务器参数、百炼 API 凭证、百度 API 凭证、Provider 选择、模型名称、视觉处理参数、音频参数、成本控制参数、限流参数。

### 5.2 Provider 抽象层

```
BaseProvider(ABC)
├── VisionProvider  — analyze() / analyze_stream()
├── ASRProvider     — transcribe()
├── TTSProvider     — synthesize()
└── LLMProvider     — chat() / chat_stream()
```

### 5.3 Provider 实现

- **BailianVisionProvider / BailianLLMProvider** — OpenAI 兼容协议，SSE 流式
- **BaiduASRProvider** — OAuth2 + 百度 ASR API
- **BailianTTSProvider** — DashScope TTS API

### 5.4 ChatService

多模态对话编排：有图片时先 Vision 分析 → 文本描述拼入对话 → LLM 生成回复。

### 5.5 工具模块

- `frames.py` — 视频帧缩放 + base64 转换
- `vad.py` — RMS 能量阈值语音活动检测
- `cost.py` — Token 费用估算（百炼定价）

---

## 6. 前端详细设计

### 6.1 路由设计

| 路径 | 组件 | 描述 |
|------|------|------|
| `/` | ChatView | 主聊天页面（摄像头 + 聊天 + 录音） |
| `/settings` | SettingsView | API 配置页面 |

### 6.2 页面布局

```
┌───────────────────────────────────────┐
│  Header: Vision Chat AI  [Settings]   │
├──────────┬────────────────────────────┤
│          │  Chat Messages             │
│          │                            │
│ Camera   │  ┌──────────────────────┐  │
│ Preview  │  │ User: What do you... │  │
│          │  │ AI: I can see a...   │  │
│ 640x480  │  │                      │  │
│          │  │ (streaming text...)  │  │
│          │  └──────────────────────┘  │
│ [Pause]  │                            │
│          ├────────────────────────────┤
│          │  [🎤 Record]  [Text Input]  │
│          │  [ Send ]                  │
│          ├────────────────────────────┤
│          │  Cost: 1,234 tokens ¥0.002 │
└──────────┴────────────────────────────┘
```

### 6.3 组件树与职责

```
App.vue
├── HeaderBar (router-links)
├── <router-view>
│   ├── ChatView.vue (route: /)
│   │   ├── CameraPanel.vue
│   │   │   - 打开/关闭摄像头 (getUserMedia)
│   │   │   - 实时画面预览 (<video>)
│   │   │   - Canvas 定时截图 (setInterval 2s)
│   │   │   - 帧缓存 (最多 10 帧 base64)
│   │   │   - 暂停/恢复按钮
│   │   ├── ChatMessages.vue
│   │   │   ├── ChatMessage.vue (×N)
│   │   │   │   - 用户消息气泡 (右对齐)
│   │   │   │   - AI 消息气泡 (左对齐, 支持流式追加)
│   │   │   │   - AI 消息附带 AudioPlayer
│   │   │   └── (auto-scroll to bottom)
│   │   ├── ChatInput.vue
│   │   │   - 文本输入框 (<textarea>)
│   │   │   - 发送按钮
│   │   │   - Enter 发送 / Shift+Enter 换行
│   │   ├── AudioRecorder.vue
│   │   │   - 录音按钮 (press & hold)
│   │   │   - 录音状态指示 (动画)
│   │   │   - 调用 MicRecorder service
│   │   │   - 自动填入识别结果到 ChatInput
│   │   └── CostDisplay.vue
│   │       - 展示累计 prompt_tokens
│   │       - 展示累计 completion_tokens
│   │       - 展示预估费用 (CNY)
│   │
│   └── SettingsView.vue (route: /settings)
│       - API Base URL 配置
│       - 帧捕获间隔
│       - 最大帧数
│       - 帧尺寸
│       - 音频采样率
│       - 保存/Load Defaults
```

### 6.4 核心前端服务 (Service Classes)

#### CameraManager (`services/camera.js`)

```javascript
// 接口
class CameraManager {
  async start(videoElement)     // 打开摄像头，绑定到 <video> 预览
  captureFrame()                // Canvas 截图 → JPEG base64 (640x480, q=0.85)
  startCapture(intervalMs)      // 定时截图，存入帧缓冲区
  getFrames()                   // 返回当前缓存的帧 (base64[])
  clearFrames()                 // 清空帧缓冲区
  stop()                        // 关闭摄像头
  isActive()                    // 是否正在捕获
}
```

实现：
- `navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } })`
- Canvas drawImage + toDataURL('image/jpeg', 0.85) → base64
- 帧缓冲区最大 10 帧（FIFO）

#### MicRecorder (`services/audioRecorder.js`)

```javascript
class MicRecorder {
  async start()                  // 开始录音
  async stop()                   // 停止录音，返回 PCM base64
  getAudioBase64()               // 获取音频数据
  isRecording()                  // 是否正在录音
}
```

实现：
- `navigator.mediaDevices.getUserMedia({ audio: { sampleRate: 16000, channelCount: 1 } })`
- MediaRecorder API (audio/webm 格式)
- 停止时收集 chunks → Blob → ArrayBuffer → base64
- 注意：浏览器 MediaRecorder 默认不输出 PCM，需要后端转换或使用 AudioContext + ScriptProcessor 手动采集 PCM

实际方案（两阶段）：
- **Phase 1**：MediaRecorder + WebM → 后端转换（简单但后端需支持 WebM 解码）
- **Phase 2**（优化）：AudioContext + ScriptProcessorNode 直接采集 PCM 16kHz Int16

#### AudioPlayer (`services/audioPlayer.js`)

```javascript
class AudioPlayer {
  async play(base64Audio, format)  // 解码 base64 → ArrayBuffer → AudioBuffer → 播放
  stop()                           // 停止播放
  isPlaying()                      // 是否在播放
}
```

实现：
- `atob()` 解码 base64 → Uint8Array
- `AudioContext.decodeAudioData()` 解码
- `AudioBufferSourceNode.start()` 播放

### 6.5 数据流

#### 发送对话（含视觉上下文）

```
用户点击 Send / 按 Enter
    │
    ├─ 获取 ChatInput 中的文本
    ├─ 获取 CameraManager.getFrames() → images_base64[]
    │
    ▼
POST /api/v1/chat/stream  (SSE)
    │
    ▼
逐 chunk 追加到 AI 消息气泡
    │
    ▼
流结束 → 提取 usage → CostDisplay 更新
    │
    ▼
(可选) 用户点击播放按钮 → POST /api/v1/tts → AudioPlayer.play()
```

#### 语音识别流程

```
用户按住录音按钮
    │
    ▼
MicRecorder.start()
    │
    ▼ 用户松开
MicRecorder.stop() → audio_base64
    │
    ▼
POST /api/v1/asr
    │
    ▼
识别文本 → 填入 ChatInput → 自动聚焦
```

### 6.6 API 通信层 (`api/`)

```javascript
// api/index.js — axios 实例
const apiClient = axios.create({
  baseURL: '/api/v1',
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' }
})

// SSE 流式读取（不使用 EventSource，因其不支持 POST）
async function* streamChat(messages, images_base64, options) {
  const response = await fetch('/api/v1/chat/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages, images_base64, ...options })
  })
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    // parse SSE: "data: {...}\n\n"
    const lines = buffer.split('\n\n')
    buffer = lines.pop()
    for (const line of lines) {
      if (line.startsWith('data: ') && line !== 'data: [DONE]') {
        yield JSON.parse(line.slice(6))
      }
    }
  }
}
```

### 6.7 状态管理

不使用 Vuex，采用以下方案：

- **组件级状态**：各组件内部 `data()` 管理自身状态
- **跨组件通信**：通过 `$root` EventBus（`this.$root.$emit / $on`）
- **全局状态**：`ChatView` 作为主页面持有核心状态（消息列表、帧缓存、累计 cost），通过 props 传递给子组件

```
ChatView (根状态)
├── messages: []         → ChatMessages (props)
├── frames: []           → CameraPanel (emit)
├── totalTokens: {prompt, completion} → CostDisplay (props)
├── isRecording: bool    → AudioRecorder (emit)
└── isStreaming: bool    → ChatInput (props, 流式时禁用发送)
```

---

## 7. API 接口设计

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/v1/chat` | POST | 多模态对话（非流式） |
| `/api/v1/chat/stream` | POST | 多模态对话（SSE 流式） |
| `/api/v1/vision` | POST | 图片分析 |
| `/api/v1/asr` | POST | 语音识别 |
| `/api/v1/tts` | POST | 语音合成 |
| `/health` | GET | 健康检查 |

### 7.1 Chat

```
POST /api/v1/chat
{
  "messages": [{"role": "user", "content": "What do you see?"}],
  "images_base64": ["/9j/4AAQ..."],
  "max_tokens": 2048,
  "temperature": 0.7
}
→ { "message": {"role": "assistant", "content": "..."}, "usage": {...} }

POST /api/v1/chat/stream  (text/event-stream)
同上参数 → SSE: data: {"delta": "I "}\n\n data: {"delta": "see "}\n\n ... data: [DONE]\n\n
```

### 7.2 Vision

```
POST /api/v1/vision
{ "images_base64": [...], "prompt": "Describe this image", "max_tokens": 1024 }
→ { "description": "...", "usage": {...} }
```

### 7.3 ASR

```
POST /api/v1/asr
{ "audio_base64": "...", "format": "pcm", "rate": 16000 }
→ { "text": "How's the weather?", "confidence": 0.98 }
```

### 7.4 TTS

```
POST /api/v1/tts
{ "text": "It's sunny today", "voice": "default", "format": "mp3" }
→ { "audio_base64": "...", "format": "mp3" }
```

---

## 8. 开发模式

### 8.1 后端 Mock 模式

```bash
VISION_PROVIDER=mock ASR_PROVIDER=mock TTS_PROVIDER=mock LLM_PROVIDER=mock \
uvicorn app.main:app --reload
```

### 8.2 前端开发代理

`vue.config.js`:
```js
module.exports = {
  devServer: {
    proxy: {
      '/api': { target: 'http://localhost:8000', changeOrigin: true }
    }
  }
}
```

前端调试 URL: `http://localhost:8080`，API 请求自动代理到后端 `http://localhost:8000`。

---

## 9. 关键设计决策

| 决策 | 方案 | 理由 |
|------|------|------|
| Provider 模式 | ABC + 工厂函数 | 解耦实现，切换 Provider 不改业务代码 |
| Mock 并行开发 | 每个 Provider 一个 Mock | 无需 API Key 即可开发测试 |
| Vision→文本→LLM | Vision 先分析 → 文本描述传入 LLM | 大幅降低 token 费用 |
| 配置管理 | pydantic-settings + .env | 类型安全，环境变量覆盖 |
| 前端状态管理 | 无 Vuex，props + EventBus | 状态简单，无需引入额外依赖 |
| SSE 流式 | fetch + ReadableStream | 支持 POST 请求，EventSource 不支持 |
| 帧捕获 | Canvas toDataURL | 精确控制尺寸和质量 |
| 音频录制 | MediaRecorder + WebM | 浏览器原生，开发阶段简化实现 |
| VAD | RMS 能量阈值 | 简单高效，无需 ML 模型 |
| 部署代理 | vue.config.js proxy | 开发时前后端独立运行，无跨域问题 |

---

## 10. 实施计划

### Phase 1 — 后端核心（已完成）

- [x] Provider 抽象基类 + Mock 实现
- [x] Bailian Vision/LLM/TTS Provider
- [x] Baidu ASR Provider
- [x] 工厂函数 + 依赖注入
- [x] ChatService 多模态编排
- [x] 5 个 API 端点
- [x] 工具模块 (frames/vad/cost)
- [x] 异常体系

### Phase 2 — 前端基础框架（待实现）

- [ ] Vue 项目配置 (router + axios + proxy)
- [ ] 页面布局与路由
- [ ] CameraManager 摄像头管理
- [ ] MicRecorder 录音服务
- [ ] AudioPlayer TTS 播放

### Phase 3 — 前端核心交互（待实现）

- [ ] ChatView 聊天页面
- [ ] ChatMessages + 流式显示
- [ ] ChatInput 输入组件
- [ ] CameraPanel 摄像头面板
- [ ] AudioRecorder 录音按钮

### Phase 4 — 成本展示与设置（待实现）

- [ ] CostDisplay 实时费用
- [ ] SettingsView 配置页面
- [ ] 端到端集成联调

### Phase 5 — 后端增强

- [ ] Provider 重试/超时/错误映射
- [ ] 中间件（日志/限流/异常处理）
- [ ] Provider 健康检查

### Phase 6 — 测试

- [ ] Provider 单元测试
- [ ] Service 单元测试
- [ ] API 集成测试
- [ ] CI 配置

### Phase 7 — 部署

- [ ] Dockerfile + docker-compose
- [ ] 部署文档
