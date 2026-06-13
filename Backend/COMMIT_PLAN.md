# Vision Chat AI — 细粒度 PR 提交计划

> **PR 规范：**
> - 每个 PR 只做一件事，尽可能小、粒度尽可能细
> - 大功能拆分为多个独立 PR 分步提交
> - 每次合并后 `main` 分支必须保持可运行
> - 每个 PR 必须包含：标题、功能描述、实现思路、测试方式

---

## Phase 1 — 后端核心（已实现，待提交 PR）

### PR 1.1: 添加基于 pydantic-settings 的配置管理

**标题：** `feat: add pydantic-settings based configuration management`

**功能描述：** 通过 `Settings(BaseSettings)` 类实现集中化配置，自动从 `.env` 文件加载。涵盖服务器、Provider、模型、视觉参数、音频参数、成本控制、限流等所有配置项。

**实现思路：** 使用 `pydantic-settings.BaseSettings`，通过 `@lru_cache` 装饰 `get_settings()` 实现单例模式。

**涉及文件：** `app/config.py`

**测试方式：** 设置 `DEBUG=true` 启动服务，验证配置值从 `.env` 正确读取。

---

### PR 1.2: 添加 Chat/Vision/ASR/TTS 请求响应数据模型

**标题：** `feat: add request/response Pydantic models for chat, vision, ASR, TTS`

**功能描述：** 为四个 API 域定义数据校验模型，包含输入约束（字段范围、必填/可选）和输出结构（含 `usage` token 追踪字段）。

**实现思路：** 纯 Pydantic `BaseModel` 类，带类型注解和字段校验器。

**涉及文件：** `app/models/chat.py`, `app/models/vision.py`, `app/models/asr.py`, `app/models/tts.py`

**测试方式：** 导入模型，用合法/非法数据实例化，验证非法输入触发校验错误。

---

### PR 1.3: 添加分层异常体系

**标题：** `feat: add ProviderError exception hierarchy and APIError model`

**功能描述：** 结构化异常类型：`ProviderError`（基类）→ `ProviderAuthError`/`ProviderQuotaError`/`ProviderRateLimitError`/`ASRError`/`TTSError`。外加 `APIError` Pydantic 模型用于统一 HTTP 错误响应格式。

**实现思路：** `ProviderError` 继承 `Exception`，携带 `provider_name` 和可选的 `cause`。`APIError` 继承 `BaseModel`，包含 `code`/`message`/`details` 三个字段。

**涉及文件：** `app/core/exceptions.py`

**测试方式：** 抛出每种异常类型，验证 `str()` 输出和属性值。

---

### PR 1.4: 添加 Provider 抽象基类

**标题：** `feat: add Provider ABCs (Vision/ASR/TTS/LLM) and result dataclasses`

**功能描述：** 定义所有 AI 能力的抽象契约。四个 Provider 基类 + 四个带 `__slots__` 的结果数据类，节省内存。

**实现思路：** `ABC` + `@abstractmethod` 装饰器。每个 Provider 包含 1-2 个抽象异步方法和可选的 `test_mode` 标记。

**涉及文件：** `app/providers/base.py`

**测试方式：** 尝试直接实例化抽象类 → `TypeError`。实例化具体子类 → 成功。

---

### PR 1.5: 添加 Mock Providers（零依赖开发模式）

**标题：** `feat: add Mock Providers for all four AI capabilities`

**功能描述：** 返回预设测试数据的 Mock 实现。无需任何 API Key 即可进行全栈开发和测试。

**实现思路：** 每个 Mock 类继承对应的 ABC，返回硬编码的中文测试数据。MockLLM 的 token 数根据输入长度估算，模拟真实响应。

**涉及文件：** `app/providers/mock.py`

**测试方式：** 导入 Mock Providers，调用 `analyze()`/`transcribe()`/`synthesize()`/`chat()`，验证返回结果对象结构正确。

---

### PR 1.6: 添加 Provider 工厂函数（模块级单例 + 配置驱动选择）

**标题：** `feat: add Provider factory functions with config-driven provider selection`

**功能描述：** 模块级懒加载单例工厂函数，根据 `.env` 配置自动选择 Mock 或真实 Provider。

**实现思路：** 四个 `get_*_provider()` 函数。全局 `None` → 首次调用时创建 → 永久缓存。读取 `*_PROVIDER` 配置选择实现类。

**涉及文件：** `app/providers/__init__.py`

**测试方式：** 将 `.env` 中所有 Provider 设置为 `mock`，调用每个工厂函数，验证返回 Mock 实例。

---

### PR 1.7: 添加 FastAPI 依赖注入辅助函数

**标题：** `feat: add FastAPI Depends helpers for Provider injection`

**功能描述：** 薄封装函数，将工厂函数包装为 FastAPI `Depends()` 可直接使用的参数。

**实现思路：** 四个 `async resolve_*_provider()` 函数，返回对应的 Provider 类型。

**涉及文件：** `app/core/deps.py`

**测试方式：** 验证导入正常，调用函数返回正确类型。

---

### PR 1.8: 添加工具模块（帧处理/VAD/成本估算）

**标题：** `feat: add utility modules for frame processing, voice detection, and cost estimation`

**功能描述：** 三个工具模块：`frames.py`（缩放 + base64 编码）、`vad.py`（RMS 能量语音检测）、`cost.py`（百炼定价费用估算）。

**实现思路：** PIL `Image.resize(LANCZOS)` 处理帧，`numpy` RMS 计算做 VAD，简单算术做费用估算。

**涉及文件：** `app/utils/frames.py`, `app/utils/vad.py`, `app/utils/cost.py`

**测试方式：** 用样本图片字节测试 `resize_frame()`，用样本 float32 数组测试 `detect_speech()`，用样本 token 数测试 `estimate_cost()`。

---

### PR 1.9: 添加 ChatService 多模态对话编排

**标题：** `feat: add ChatService combining Vision analysis with LLM conversation`

**功能描述：** 接收 Vision 和 LLM Provider，编排对话流程：有图片时先调用 Vision 分析 → 将画面描述注入对话上下文 → 再调用 LLM 生成回复。支持流式和非流式两种模式。

**实现思路：** `ChatService(llm, vision)`。`chat()` 和 `chat_stream()` 方法。`_build_vision_prompt()` 提取最近 3 条用户消息作为视觉分析的上下文提示词。

**涉及文件：** `app/services/chat.py`

**测试方式：** 用 MockVision + MockLLM 实例化，分别测试有/无图片的 `chat()` 调用，验证 Provider 调用顺序和消息拼接逻辑正确。

---

### PR 1.10: 添加 Bailian Vision 和 LLM Provider

**标题：** `feat: add Bailian Vision and LLM providers (OpenAI-compatible protocol)`

**功能描述：** 阿里云百炼（DashScope）的真实 Provider 实现。使用 OpenAI 兼容的 `/chat/completions` 接口，通过 `image_url` data URI 支持图片输入。

**实现思路：** `httpx.AsyncClient` 连接复用。非流式：POST → 解析 JSON。流式：POST with `stream: true` → SSE 行解析 → yield 增量文本。支持每次请求覆盖模型名称。

**涉及文件：** `app/providers/llm/bailian.py`

**测试方式：** 配置 `BAILIAN_API_KEY`，`VISION_PROVIDER=bailian`，`LLM_PROVIDER=bailian`，分别调用 `analyze()` 测试图片和 `chat()` 测试对话。

---

### PR 1.11: 添加百度 ASR Provider

**标题：** `feat: add Baidu ASR provider (OAuth2 token + ASR API)`

**功能描述：** 百度智能云语音识别 Provider。处理 OAuth2 token 获取、缓存和自动刷新。将 PCM 16kHz 音频转写为中文文本。

**实现思路：** OAuth2 `client_credentials` 授权 → 缓存 token，提前 60 秒刷新。POST 到 `vop.baidu.com/server_api`，携带 `{format, rate, token, speech, len}`。将错误码 `err_no` 映射为异常。

**涉及文件：** `app/providers/asr/baidu.py`

**测试方式：** 配置 `BAIDU_API_KEY`、`BAIDU_SECRET_KEY`，`ASR_PROVIDER=baidu`，用测试 PCM 音频调用 `transcribe()`。

---

### PR 1.12: 添加 Bailian TTS Provider

**标题：** `feat: add Bailian TTS provider (Qwen3-TTS via DashScope API)`

**功能描述：** 使用 Qwen3-TTS 模型的语音合成 Provider。将中文文本转换为 MP3 音频，以 base64 编码返回。

**实现思路：** POST 到 DashScope TTS 接口 → 接收音频 URL → 下载音频字节 → base64 编码。支持音色选择和格式选项。

**涉及文件：** `app/providers/tts/bailian.py`

**测试方式：** 配置 `BAILIAN_API_KEY`，`TTS_PROVIDER=bailian`，用测试中文文本调用 `synthesize()`，验证返回 base64 音频。

---

### PR 1.13: 添加 API 路由层（5 个端点 + 路由聚合）

**标题：** `feat: add /api/v1 routes for chat, vision, ASR, TTS with router aggregation`

**功能描述：** 五个 FastAPI 路由模块 + 聚合路由器。每个端点完成输入校验 → 调用 Provider → 返回响应。错误统一包装为 HTTP 500。

**实现思路：** Pydantic 请求模型 → `Depends(resolve_*_provider)` → provider 方法 → Pydantic 响应模型。SSE 端点使用 `StreamingResponse` + `text/event-stream`。

**涉及文件：** `app/api/v1/router.py`, `app/api/v1/chat.py`, `app/api/v1/vision.py`, `app/api/v1/asr.py`, `app/api/v1/tts.py`

**测试方式：** Mock 模式启动服务，`curl` 每个端点发送合法 JSON 请求体，验证返回 200。

---

### PR 1.14: 添加 FastAPI 应用入口

**标题：** `feat: add FastAPI app with CORS, lifespan, router, and health check`

**功能描述：** 应用入口，将 CORS 中间件、`/api/v1` 路由、`GET /health` 健康检查、异步 lifespan 上下文全部串联。

**实现思路：** `FastAPI()` 带 title/version。`CORSMiddleware` 开发阶段允许所有来源。`asynccontextmanager` lifespan 预留启动/关闭钩子。健康检查返回 `{"status": "ok"}`。

**涉及文件：** `app/main.py`

**测试方式：** `uvicorn app.main:app`，`curl http://localhost:8000/health` → `{"status": "ok"}`。

---

### PR 1.15: 添加完整设计文档

**标题：** `docs: add comprehensive system design document`

**功能描述：** 涵盖架构设计、用户故事、成本控制策略、数据流、实施计划、关键设计决策的完整设计文档。

**涉及文件：** `DESIGN.md`

---

## Phase 2 — 前端基础框架

### PR 2.1: 配置 Vue 项目（router + axios + 开发代理）

**标题：** `feat: add vue-router, axios, and dev proxy configuration`

**功能描述：** 安装 `vue-router` 和 `axios`，创建两个路由（`/` → ChatView，`/settings` → SettingsView），配置 axios 实例（base URL、超时、拦截器）。在 `vue.config.js` 中添加开发代理，将 `/api` 请求转发到后端 `localhost:8000`。

**实现思路：**
- `npm install vue-router axios`
- `src/router/index.js` — 路由定义
- `src/api/index.js` — axios 实例，含错误处理拦截器
- `vue.config.js` — `devServer.proxy` 配置

**涉及文件：** `src/router/index.js`, `src/api/index.js`, `vue.config.js`（修改）, `src/main.js`（修改）

**测试方式：** `npm run serve`，访问 `http://localhost:8080/` 和 `/settings`，验证两个路由正常工作。验证 `/api/v1/health` 请求被代理到后端。

---

### PR 2.2: 创建页面布局（顶栏 + router-view）

**标题：** `feat: add app layout with header bar and router-view`

**功能描述：** 替换默认的 App.vue 为正式页面布局：固定顶部导航栏显示应用标题和设置入口链接，`<router-view>` 展示页面内容，全局基础 CSS 重置。

**实现思路：** 顶栏使用 flexbox 布局，当前路由高亮，简洁配色方案。全局重置样式和 body 基础样式写在 App.vue 中。

**涉及文件：** `src/App.vue`（覆盖脚手架默认文件）

**测试方式：** 访问应用，看到包含"Vision Chat AI"标题和"设置"链接的顶栏。点击设置链接 → URL 变为 `/settings`。

---

### PR 2.3: 添加 CameraManager 摄像头管理服务

**标题：** `feat: add CameraManager service for webcam preview and frame capture`

**功能描述：** JavaScript 类，封装 `getUserMedia` 摄像头访问和 Canvas API 帧捕获，支持可配置的分辨率和 JPEG 质量。

**实现思路：**
- `start(videoElement)` — 请求摄像头权限，绑定视频流到 `<video>`
- `captureFrame()` — Canvas `drawImage` + `toDataURL('image/jpeg', 0.85)` → base64
- `startCapture(intervalMs)` — `setInterval` 自动截图，FIFO 缓冲（最多 10 帧）
- `getFrames()`, `clearFrames()`, `stop()`, `isActive()`

**涉及文件：** `src/services/camera.js`

**测试方式：** 浏览器中调用 `start()`，验证视频预览可见。调用 `captureFrame()`，验证返回 base64 字符串。调用 `startCapture(2000)`，验证缓冲区增长。

---

### PR 2.4: 添加 MicRecorder 录音服务

**标题：** `feat: add MicRecorder service for browser-based audio recording`

**功能描述：** JavaScript 类，使用 `MediaRecorder` API 录制麦克风音频，转为 base64 供 ASR API 传输。

**实现思路：**
- `start()` — `getUserMedia({audio})` → `MediaRecorder`
- `stop()` — 收集 chunks → Blob → ArrayBuffer → base64
- 音频格式：第一阶段使用 WebM 容器，后续优化为 PCM 直接采集

**涉及文件：** `src/services/audioRecorder.js`

**测试方式：** 调用 `start()`，等待 2 秒，`stop()`，验证 `getAudioBase64()` 返回有效的 base64 字符串。

---

### PR 2.5: 添加 AudioPlayer TTS 播放服务

**标题：** `feat: add AudioPlayer service for base64 audio decoding and playback`

**功能描述：** JavaScript 类，使用 Web Audio API 解码 base64 编码的音频（MP3）并通过扬声器播放。

**实现思路：**
- `play(base64, format)` — `atob()` → `Uint8Array` → `AudioContext.decodeAudioData()` → `AudioBufferSourceNode.start()`
- `stop()`, `isPlaying()`

**涉及文件：** `src/services/audioPlayer.js`

**测试方式：** 传入有效的 MP3 base64 字符串（来自 Mock TTS），调用 `play()`，验证扬声器输出音频。

---

## Phase 3 — 前端核心 UI

### PR 3.1: 添加 ChatMessages 消息列表组件（支持流式显示）

**标题：** `feat: add ChatMessages component with real-time SSE streaming text display`

**功能描述：** 可滚动的消息列表，用户消息靠右显示，AI 消息靠左显示。支持 SSE 流式响应时逐字追加文本。

**实现思路：** Props 接收 `messages` 数组。每条消息包含 `role`、`content`、`isStreaming` 标记。`updated()` 钩子自动滚动到底部。AI 流式消息通过响应式更新实时显示。

**涉及文件：** `src/components/ChatMessages.vue`, `src/components/ChatMessage.vue`

**测试方式：** 传入测试消息数组，验证渲染效果。模拟流式输出：逐个字符追加到最后一条消息的 content，验证实时更新和自动滚动。

---

### PR 3.2: 添加 ChatInput 输入组件

**标题：** `feat: add ChatInput component with textarea and send button`

**功能描述：** 文本输入区 + 发送按钮。Enter 发送，Shift+Enter 换行。AI 流式输出期间禁用发送。页面加载时自动聚焦。

**实现思路：** `<textarea>` 配合 `v-model`，`@keydown.enter` 事件处理检测 Shift 键。通过 `$emit('send')` 传递文本内容。发送后清空输入框。

**涉及文件：** `src/components/ChatInput.vue`

**测试方式：** 输入文字，按 Enter，验证 `send` 事件携带正确内容且输入框清空。验证 Shift+Enter 插入换行。

---

### PR 3.3: 添加 CameraPanel 摄像头面板组件

**标题：** `feat: add CameraPanel component with live preview and frame capture controls`

**功能描述：** 以 640x480 显示实时摄像头画面的视频预览面板。提供开始/停止采集、暂停/恢复控件和已捕获帧数指示器。

**实现思路：** 使用 `CameraManager` 服务。`<video>` 元素显示预览。隐藏 Canvas 做帧截图。开始/暂停按钮控制 `setInterval` 定时器。

**涉及文件：** `src/components/CameraPanel.vue`

**测试方式：** 点击开始 → 摄像头权限弹窗 → 允许 → 视频预览可见 → 每 2 秒帧计数递增 → 点击暂停 → 计数停止。

---

### PR 3.4: 添加 AudioRecorder 录音按钮组件

**标题：** `feat: add AudioRecorder component with press-and-hold recording button`

**功能描述：** 按住录音、松开发送式麦克风按钮。录音时红色脉冲指示灯提供视觉反馈。松开发送 ASR 识别，将结果填入 ChatInput。

**实现思路：** 使用 `MicRecorder` 服务。`@mousedown`/`@touchstart` → `start()`。`@mouseup`/`@touchend` → `stop()` → POST ASR → `$emit('recognized', text)`。

**涉及文件：** `src/components/AudioRecorder.vue`

**测试方式：** 按住录音按钮 → 红色指示灯脉冲 → 说话 → 松开 → ASR API 被调用 → 识别文本通过事件发出。验证无麦克风权限时按钮禁用。

---

### PR 3.5: 添加 ChatView 主聊天页面

**标题：** `feat: add ChatView page integrating camera, chat, and audio recording`

**功能描述：** 主聊天页面，将 CameraPanel、ChatMessages、ChatInput、AudioRecorder 串联为完整交互流程。管理消息状态、帧缓冲区和 API 调用。

**实现思路：**
- 状态：`messages[]`, `frames[]`, `isStreaming`, `totalTokens`
- `sendMessage(text)` → 结合当前帧 → `POST /chat/stream` → SSE 读取循环 → 逐块追加到 AI 消息
- 语音识别回填：接收文字 → 填入 ChatInput
- `callTTS(text)` → `POST /tts` → `AudioPlayer.play()`

**涉及文件：** `src/views/ChatView.vue`

**测试方式：** 完整流程：启动摄像头 → 输入文字 → 发送 → 看到流式 AI 回复 → 录音 → 识别文字显示在输入框 → 携带摄像头帧发送 → 验证 AI 结合视觉上下文回复。

---

## Phase 4 — 成本展示与设置

### PR 4.1: 添加 CostDisplay 实时费用展示组件

**标题：** `feat: add CostDisplay component showing real-time token usage and cost estimate`

**功能描述：** 底部状态栏，展示累计 prompt tokens、completion tokens 和预估费用（CNY）。每次 AI 回复后自动更新。

**实现思路：** Props 接收 `promptTokens`、`completionTokens`、`costCny`。简洁的格式化展示。开启新对话时重置。

**涉及文件：** `src/components/CostDisplay.vue`

**测试方式：** 发送多条消息，验证每次 AI 回复后 token 数和费用逐步累加。

---

### PR 4.2: 添加 SettingsView 设置页面

**标题：** `feat: add SettingsView page for API and capture configuration`

**功能描述：** 配置 API 地址、帧采集间隔、最大帧数、帧尺寸、音频采样率的设置页面。保存到 `localStorage`，启动时自动读取。

**实现思路：** 表单 `v-model` 绑定 `localStorage` 值。"恢复默认"按钮重置为出厂设置。修改即时生效无需重启。

**涉及文件：** `src/views/SettingsView.vue`

**测试方式：** 将帧间隔改为 5 秒 → 回到 ChatView → 验证帧采样间隔变为 5 秒。刷新页面 → 验证保存的值持久化。

---

### PR 4.3: 端到端集成与交互打磨

**标题：** `feat: add error handling, loading states, and UI polish`

**功能描述：** API 失败时全局错误提示。耗时操作显示加载动画。请求进行中禁用相关按钮。移动端响应式布局适配。

**实现思路：**
- axios 响应拦截器 → 错误 toast 提示
- `isLoading` 标记控制加载动画显示
- CSS media queries 移动端布局（小屏幕摄像头面板叠到聊天区下方）

**涉及文件：** `src/api/index.js`（修改）, `src/App.vue`（修改）, 各组件 CSS 更新

**测试方式：** 停止后端 → 发送消息 → 验证错误提示出现。调整浏览器窗口到移动端宽度 → 验证布局纵向堆叠。

---

## Phase 5 — 后端增强

### PR 5.1: 为所有 Provider 增加重试策略与超时配置

**标题：** `feat: add retry policy and configurable timeouts for all providers`

**功能描述：** 为 Bailian 和 Baidu Provider 添加指数退避重试（3 次）和可配置的 HTTP 超时。

**涉及文件：** `app/providers/llm/bailian.py`, `app/providers/asr/baidu.py`, `app/providers/tts/bailian.py`, `app/config.py`

**测试方式：** Mock httpx 前两次失败、第三次成功，验证重试行为。设置 timeout=1，验证超时错误。

---

### PR 5.2: 添加中间件（日志/限流/全局异常处理）

**标题：** `feat: add logging, rate limiting, and global exception handler middleware`

**功能描述：** 请求日志记录（method/path/duration）、Token Bucket 限流器、统一异常响应格式。

**涉及文件：** `app/middleware/logging.py`, `app/middleware/rate_limit.py`, `app/middleware/exceptions.py`

**测试方式：** 发送请求 → 验证日志输出。60 秒内发送 61 次请求 → 验证返回 429。触发 ProviderError → 验证返回结构化 JSON 错误。

---

## Phase 6 — 测试

### PR 6.1: 建立 pytest 测试基础设施

**标题：** `test: add pytest fixtures, conftest, and FastAPI test client`

**涉及文件：** `tests/conftest.py`

---

### PR 6.2: 编写 Provider 层单元测试

**标题：** `test: add unit tests for Mock providers and real provider parsing`

**涉及文件：** `tests/unit/test_mock_providers.py`, `tests/unit/test_bailian_provider.py`, `tests/unit/test_baidu_asr.py`

---

### PR 6.3: 编写 API 集成测试

**标题：** `test: add integration tests for all API endpoints`

**涉及文件：** `tests/integration/test_chat_api.py`, `tests/integration/test_vision_api.py`, `tests/integration/test_asr_api.py`, `tests/integration/test_tts_api.py`

---

### PR 6.4: 配置 CI 流水线

**标题：** `ci: add GitHub Actions CI with lint, test, and coverage`

**涉及文件：** `.github/workflows/ci.yml`

---

## Phase 7 — 部署

### PR 7.1: 添加 Dockerfile 和 docker-compose

**标题：** `build: add multi-stage Dockerfile and docker-compose for deployment`

**涉及文件：** `Dockerfile`, `docker-compose.yml`

---

### PR 7.2: 添加部署文档

**标题：** `docs: add deployment guide`

**涉及文件：** `DEPLOY.md`

---

## 附录：PR 提交规范模板

每个 PR 必须包含以下内容：

```
## 标题
<type>: <一句英文总结>

## 功能描述
本 PR 做了什么、如何使用。

## 实现思路
简要技术方案或核心实现逻辑。

## 测试方式
如何验证功能正常运行，分步骤说明。

## 检查清单
- [ ] 代码无编译错误
- [ ] 手动测试通过
- [ ] 无新增 lint 警告
- [ ] 合并后 main 分支保持可运行
```
