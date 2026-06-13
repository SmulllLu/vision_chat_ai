# Vision Chat AI — 前端

> 七牛云暑期训练营第四期课题一：多模态 AI 视觉对话助手

基于 Vue 2 的暗色主题前端，支持摄像头实时预览、免提语音对话、流式 AI 回复、TTS 语音合成。

---

## 功能特性

### 视觉能力
- **摄像头卡片**：圆角阴影卡片式设计，自适应 4:3 比例，无黑边无裁切
- **智能帧捕获**：Canvas 截图 → JPEG 压缩（640×480, q=0.85），每 2 秒采样，最多缓存 10 帧
- **一键开关**：底部输入栏 📷 按钮控制摄像头开关，滑入滑出过渡动画

### 多模态对话
- **视觉上下文**：摄像头帧自动随消息发送，AI（qwen-vl-plus 视觉模型）结合画面内容智能回应
- **流式输出**：SSE 流式逐字输出，AI 回复中显示闪烁光标 ▎，支持中途取消
- **对话风格**：口语化自然回复，像朋友视频聊天

### 语音对话模式
- **免提语音**：打开摄像头自动激活，连续监听无需按键
- **前端 VAD**：能量检测（RMS > 0.01），自动识别说话/停顿
- **自动发送**：停顿 2 秒后自动截断语音 → ASR 识别 → 填入输入框 → 自动发送
- **自动朗读**：AI 回复完成后自动 TTS 语音合成并播放

### UI 设计
- **暗色主题**：CSS Variables 设计系统，毛玻璃输入栏
- **SVG 图标**：14 个矢量图标组件，跨平台一致渲染
- **消息头像**：AI（蓝紫渐变）/ 用户（灰色）圆形头像区分
- **过渡动画**：摄像头面板滑入滑出、消息淡入、空状态入场

### 成本控制
- 客户端 JPEG 压缩 + 定时采样 + 最大帧数限制
- 后端 100K tokens / ¥5.0 上限保护
- 实时 Token 计数显示

---

## 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue | 2.6.x | 前端框架 |
| vue-router | 3.x | 单页路由 |
| axios | 1.x | HTTP 客户端 |
| Canvas API | — | 摄像头帧捕获 |
| AudioContext API | — | PCM 音频采集 + 前端 VAD |
| Web Audio API | — | TTS 音频播放 |
| CSS Variables | — | 暗色主题设计系统 |

---

## 设计系统

### 暗色主题

```
背景最深 #0f1419 → 面板 #1a1f2e → 输入框 rgba(255,255,255,0.04) → 毛玻璃 rgba(26,31,46,0.88)
主色 #4a6cf7（蓝紫）  成功 #22c55e  危险 #ef4444  警告 #eab308
文字 #e8edf5 → 次要 #a0aec0 → 提示 #64748b
```

### 组件架构

```
App.vue
├── HeaderBar (固定顶部导航)
│   └── AppIcon (SVG 图标)
└── <router-view>
    ├── ChatView (/)
    │   ├── CameraPanel      摄像头卡片（开启时显示）
    │   │   └── AppIcon
    │   ├── ChatMessages     消息列表
    │   │   └── ChatMessage  消息气泡 (×N)
    │   │       ├── AppIcon  头像
    │   │       └── AudioPlayer  TTS 播放
    │   ├── ChatInput        输入区域
    │   │   ├── AudioRecorder 录音按钮
    │   │   ├── AppIcon      摄像头按钮
    │   │   └── 语音指示器
    │   └── CostDisplay      费用显示
    └── SettingsView (/settings)
```

### 服务层

| 类 | 文件 | 职责 |
|----|------|------|
| CameraManager | `services/camera.js` | 摄像头管理 + 帧捕获 |
| MicRecorder | `services/audioRecorder.js` | 按住录音 PCM 采集 (16kHz Int16) |
| VoiceChatRecorder | `services/audioRecorder.js` | 连续录音 + 客户端 VAD |
| AudioPlayer | `services/audioPlayer.js` | TTS 音频播放 (Web Audio) |

---

## 项目结构

```
web/
├── public/
│   ├── favicon.svg          # 品牌图标
│   └── index.html
├── src/
│   ├── main.js
│   ├── App.vue
│   ├── router/index.js
│   ├── api/
│   │   ├── index.js         # axios 实例 (baseURL /api/v1, 60s timeout)
│   │   ├── chat.js          # 对话 API + SSE 流式读取
│   │   ├── asr.js           # 语音识别 API
│   │   ├── tts.js           # 语音合成 API
│   │   └── vision.js        # 视觉分析 API
│   ├── services/
│   │   ├── camera.js        # CameraManager 类
│   │   ├── audioRecorder.js # MicRecorder + VoiceChatRecorder 类
│   │   └── audioPlayer.js   # AudioPlayer 类
│   ├── views/
│   │   ├── ChatView.vue     # 主聊天页（状态持有者 + 语音模式编排）
│   │   └── SettingsView.vue # 设置页
│   ├── components/
│   │   ├── AppIcon.vue      # SVG 图标组件（14 个图标）
│   │   ├── HeaderBar.vue    # 顶部导航栏
│   │   ├── CameraPanel.vue  # 摄像头卡片
│   │   ├── ChatMessages.vue # 消息列表容器
│   │   ├── ChatMessage.vue  # 消息气泡 + 头像
│   │   ├── ChatInput.vue    # 输入栏（毛玻璃）
│   │   ├── AudioRecorder.vue # 录音按钮
│   │   ├── AudioPlayer.vue  # TTS 播放按钮
│   │   └── CostDisplay.vue  # 费用显示
│   └── styles/
│       ├── variables.css    # CSS 设计令牌
│       ├── base.css         # 全局重置
│       └── animations.css   # 关键帧动画
├── vue.config.js
└── package.json
```

---

## 快速开始

### 环境要求

- Node.js >= 14
- 后端服务运行中（默认 `localhost:8080`）

### 安装与运行

```bash
npm install
npm run serve      # 开发服务器（默认 8081 端口）
npm run build      # 生产构建
npm run lint       # 代码检查
```

### 后端 Mock 模式

```bash
cd ../Backend
VISION_PROVIDER=mock ASR_PROVIDER=mock TTS_PROVIDER=mock LLM_PROVIDER=mock \
uv run uvicorn app.main:app --host 0.0.0.0 --port 8080
```

---

## 数据流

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

### 视觉对话

```
摄像头帧 (JPEG base64) + 用户消息
    ↓
qwen-vl-plus 视觉模型 → 画面描述
    ↓ 描述注入上下文
qwen-plus 对话模型 → SSE 流式逐字输出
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
| SVG Favicon | ✅ 80+ | ✅ 41+ | ✅ 80+ | ⚠️ 部分 |
| backdrop-filter | ✅ 76+ | ✅ 103+ | ✅ 79+ | ✅ 9+ |

---

## 相关文档

- [项目总体设计](../DESIGN.md)
- [后端文档](../Backend/)
- [提交方案](../Backend/COMMIT_PLAN.md)
