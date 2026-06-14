# Vision Chat AI

> 七牛云暑期训练营第四期课题一 — 多模态 AI 视觉对话助手

基于 Vue 2 + FastAPI 的多模态 AI 对话应用，支持摄像头实时预览、免提语音对话、流式 AI 回复、TTS 语音合成。采用国产 AI 模型方案，单次对话成本仅约 ¥0.005。

---

## 功能特性

### 视觉理解
- 摄像头实时预览，圆角卡片式展示，自适应 4:3 比例
- Canvas 截图 → JPEG 压缩（640×480, quality=0.85），每帧体积从 ~2MB 降至 ~50KB
- 每 2 秒采样一帧，最多缓存 10 帧，自动随消息发送
- AI 结合画面内容进行智能对话

### 语音输入（ASR）
- 推送录音模式：按住录音，松开发送
- 语音对话模式：打开摄像头自动激活，连续监听无需按键
- 前端 VAD（能量检测 RMS > 0.01）自动识别说话/停顿，停顿 2 秒后自动截断发送

### 语音输出（TTS）
- AI 回复自动转为语音播放
- 语音对话模式下自动朗读 AI 回复，实现全免提交互

### 对话体验
- **流式输出**：SSE 逐字显示，AI 回复中显示闪烁光标，支持中途取消
- **语音对话循环**：聆听 → 识别 → 回复 → 朗读 → 继续聆听，全程无需按键
- **成本显示**：实时展示累计 token 数和预估费用（CNY）

### UI 设计
- 暗色主题（CSS Variables 设计系统），毛玻璃输入栏
- 14 个 SVG 矢量图标
- 摄像头面板滑入滑出、消息淡入等过渡动画

---

## 系统架构

```
┌────────────────────────────────────────────────────────────┐
│                     Browser (Vue 2)                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐ │
│  │ Camera   │ │  Audio   │ │  Audio   │ │   Settings   │ │
│  │ Manager  │ │ Recorder │ │  Player  │ │ (localStorage)│ │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘ │
│                        │ HTTP/SSE                           │
└────────────────────────┼───────────────────────────────────┘
                         │
┌────────────────────────┼───────────────────────────────────┐
│              FastAPI Server (Python)                         │
│  ┌─────────────────────┼──────────────────────────────────┐ │
│  │            API Routes (/api/v1)                         │ │
│  │   /chat  /chat/stream  /vision  /asr  /tts            │ │
│  └─────────────────────┼──────────────────────────────────┘ │
│  ┌─────────────────────┼──────────────────────────────────┐ │
│  │               ChatService                               │ │
│  │    Vision 分析图片 → 文本描述 → 注入 LLM 上下文           │ │
│  └─────────────────────┼──────────────────────────────────┘ │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐ │
│  │  Vision  │ │   LLM    │ │   ASR    │ │     TTS      │ │
│  │ Provider │ │ Provider │ │ Provider │ │   Provider   │ │
│  │(qwen-vl) │ │(qwen)    │ │ (Baidu)  │ │(qwen3-tts)  │ │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘ │
└────────────────────────────────────────────────────────────┘
```

### 多模态对话流水线

```
摄像头帧 (JPEG base64) + 用户消息
    ↓
qwen-vl-plus 视觉模型 → 画面描述文本
    ↓ 将描述作为隐藏上下文注入
qwen-plus 对话模型 → SSE 流式逐字输出
```

### 语音对话模式

```
摄像头开启 → VoiceChatRecorder 启动
    ↓ 连续录音 + 前端 VAD
检测到说话 → 收集 PCM → 停顿 2s → 截断
    ↓ base64
POST /api/v1/asr → 百度 ASR
    ↓ 文字
填入输入框 → 自动发送
    ↓ 附带摄像头帧
POST /api/v1/chat/stream → SSE 流式回复
    ↓ AI 完成
POST /api/v1/tts → 语音合成 → AudioPlayer 播放
    ↓
循环监听下一段语音
```

---

## 技术栈

### 前端

| 技术 | 用途 |
|------|------|
| Vue 2.6 + vue-router 3.x | SPA 框架与路由 |
| axios 1.x | HTTP 客户端（SSE 流式请求） |
| Canvas API | 摄像头帧截取与压缩 |
| AudioContext API | PCM 音频采集 + 前端 VAD |
| Web Audio API | TTS 音频解码与播放 |
| CSS Variables | 暗色主题设计系统 |

### 后端

| 技术 | 用途 |
|------|------|
| Python >= 3.11 | 运行时 |
| FastAPI + Uvicorn | Web 框架与 ASGI 服务器 |
| Pydantic v2 + pydantic-settings | 数据校验与配置管理 |
| httpx | 异步 HTTP 客户端（调用 AI API） |
| Pillow + numpy | 图像处理与 VAD 计算 |
| tiktoken | Token 计数 |
| uv | Python 包管理器 |

### AI 模型

| 能力 | 模型 | 平台 | 成本 |
|------|------|------|------|
| 视觉理解 | Qwen VL Plus | 阿里云百炼 | ≈¥0.002/5 帧 |
| 大语言模型 | Qwen Plus | 阿里云百炼 | ≈¥0.003/对话 |
| 语音识别 | 百度语音识别 | 百度智能云 | 免费额度 |
| 语音合成 | Qwen3-TTS Flash | 阿里云百炼 | 免费（100 万字符/月） |

---

## 项目结构

```
vision_chat_ai/
├── Backend/                    # Python 后端
│   ├── app/
│   │   ├── main.py             # FastAPI 入口
│   │   ├── config.py           # pydantic-settings 配置
│   │   ├── api/v1/             # API 路由层
│   │   │   ├── router.py       # 路由聚合
│   │   │   ├── chat.py         # 多模态对话端点
│   │   │   ├── vision.py       # 图片分析端点
│   │   │   ├── asr.py          # 语音识别端点
│   │   │   └── tts.py          # 语音合成端点
│   │   ├── services/
│   │   │   └── chat.py         # ChatService 对话编排
│   │   ├── providers/          # AI Provider 抽象层
│   │   │   ├── base.py         # ABC 基类
│   │   │   ├── mock.py         # Mock 实现（无需 API Key）
│   │   │   ├── __init__.py     # 工厂函数
│   │   │   ├── llm/bailian.py  # 百炼 LLM + Vision
│   │   │   ├── asr/baidu.py    # 百度 ASR
│   │   │   └── tts/bailian.py  # 百炼 TTS
│   │   ├── models/             # Pydantic 数据模型
│   │   ├── core/               # 依赖注入 + 异常体系
│   │   └── utils/              # 帧处理、VAD、费用计算
│   └── tests/                  # 单元测试 + 集成测试
│
└── web/                        # Vue 2 前端
    ├── src/
    │   ├── App.vue             # 根组件
    │   ├── router/index.js     # 路由（/ 和 /settings）
    │   ├── api/                # axios 封装 + SSE
    │   ├── services/           # CameraManager、AudioRecorder、AudioPlayer
    │   ├── views/              # ChatView、SettingsView
    │   ├── components/         # UI 组件（14 个 SVG 图标）
    │   └── styles/             # 暗色主题 CSS Variables
    └── vue.config.js           # 开发代理（/api → localhost:8080）
```

---

## 快速开始

### 前置要求

- Python >= 3.11 + [uv](https://docs.astral.sh/uv/)
- Node.js >= 16 + npm

### 1. 启动后端（Mock 模式，无需 API Key）

```bash
cd Backend
uv sync

VISION_PROVIDER=mock ASR_PROVIDER=mock TTS_PROVIDER=mock LLM_PROVIDER=mock \
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

Mock 模式下所有 AI 接口返回预置的中文测试数据，可完整验证前端功能。API 文档自动生成在 `http://localhost:8080/docs`。

### 2. 接入真实 AI 服务

```bash
cd Backend
cp .env.example .env
# 编辑 .env，填入凭证：
#   BAILIAN_API_KEY=sk-xxxxxxxx
#   BAIDU_API_KEY=xxxxxxxx
#   BAIDU_SECRET_KEY=xxxxxxxx

uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

### 3. 启动前端

```bash
cd web
npm install
npm run serve    # 开发服务器（端口 8081，自动代理 /api 到后端 8080）
npm run build    # 生产构建
```

访问 `http://localhost:8081` 即可使用应用。

---

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查 |
| POST | `/api/v1/chat` | 多模态对话（非流式） |
| POST | `/api/v1/chat/stream` | 多模态对话（SSE 流式） |
| POST | `/api/v1/vision` | 图片帧分析 |
| POST | `/api/v1/asr` | 语音识别（PCM → 文本） |
| POST | `/api/v1/tts` | 语音合成（文本 → Base64 音频） |

---

## 配置说明

关键环境变量（完整列表见 `Backend/.env.example`）：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `BAILIAN_API_KEY` | 阿里云百炼 API Key | — |
| `BAIDU_API_KEY` | 百度智能云 API Key | — |
| `VISION_PROVIDER` | 视觉提供者 `bailian` / `mock` | `bailian` |
| `ASR_PROVIDER` | 语音识别提供者 `baidu` / `mock` | `baidu` |
| `TTS_PROVIDER` | 语音合成提供者 `bailian` / `mock` | `bailian` |
| `LLM_PROVIDER` | 大模型提供者 `bailian` / `mock` | `bailian` |
| `VISION_MODEL` | 视觉模型名称 | `qwen-vl-plus` |
| `LLM_MODEL` | 对话模型名称 | `qwen-plus` |
| `MAX_FRAMES_PER_REQUEST` | 单次请求最大帧数 | `10` |
| `MAX_SESSION_TOKENS` | 会话 Token 上限 | `100000` |
| `MAX_SESSION_COST_CNY` | 会话费用上限（元） | `5.0` |

---

## 成本控制

| 策略 | 说明 |
|------|------|
| **帧压缩** | 客户端缩放至 640×480，JPEG 质量 85% |
| **帧采样** | 每 2 秒捕获一帧，非逐帧发送 |
| **最大帧数** | 单次请求最多 10 帧 |
| **Vision→文本→LLM** | 图片先分析为文本描述，再注入 LLM 上下文 |
| **国产模型** | Qwen + 百度方案，成本约为 OpenAI 的 1/80 |
| **流式可取消** | 用户可中途取消不满意的回复 |
| **费用追踪** | 前端实时显示 token 数和预估费用 |
| **上限保护** | 会话级 token/费用上限 |

单次完整对话预估成本：**约 ¥0.005**。

---

## 运行测试

```bash
cd Backend
uv run pytest                  # 所有测试
uv run pytest tests/unit/      # 仅单元测试
uv run pytest tests/integration/  # 仅集成测试
```

---

## 浏览器兼容性

| 功能 | Chrome | Firefox | Edge | Safari |
|------|--------|---------|------|--------|
| 摄像头 (getUserMedia) | ✅ | ✅ | ✅ | ✅ |
| Canvas 截图 | ✅ | ✅ | ✅ | ✅ |
| 麦克风 PCM 采集 | ✅ | ✅ | ✅ | ✅ |
| SSE 流式读取 | ✅ | ✅ | ✅ | ✅ |
| Web Audio 播放 | ✅ | ✅ | ✅ | ✅ |

---

## 更多文档

- [后端文档](./Backend/README.md)
- [前端文档](./web/README.md)
- [项目演示视频](https://www.bilibili.com/video/BV144JK6mE8y)