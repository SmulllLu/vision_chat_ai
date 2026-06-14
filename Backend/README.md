# Vision Chat AI — Backend

基于 FastAPI 的多模态 AI 视觉对话助手后端服务，支持"看得见 + 听得懂 + 说得出"的智能对话。

## 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | >=3.11 | 运行环境 |
| FastAPI | >=0.115 | Web 框架 |
| Uvicorn | >=0.30 | ASGI 服务器 |
| Pydantic | >=2.0 | 数据验证 |
| pydantic-settings | >=2.0 | 配置管理 |
| httpx | >=0.27 | HTTP 客户端 |
| Pillow | >=10.0 | 图像处理 |
| numpy | >=1.26 | VAD 数值计算 |
| uv | — | 包管理 |

## 快速开始

```bash
# 安装依赖
uv sync

# Mock 模式启动（无需 API Key）
VISION_PROVIDER=mock ASR_PROVIDER=mock TTS_PROVIDER=mock LLM_PROVIDER=mock \
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

## API 接口

| 端点 | 方法 | 描述 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/v1/chat` | POST | 多模态对话 |
| `/api/v1/chat/stream` | POST | 流式对话（SSE） |
| `/api/v1/vision` | POST | 图片分析 |
| `/api/v1/asr` | POST | 语音识别 |
| `/api/v1/tts` | POST | 语音合成 |

## 模型配置

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| `VISION_MODEL` | `qwen-vl-plus` | 视觉模型（需支持多模态） |
| `LLM_MODEL` | `qwen-turbo` | 对话模型（快速响应） |
| `TTS_MODEL` | `qwen3-tts-flash` | 语音合成模型 |
| `TTS_VOICE` | `Cherry` | 默认 TTS 音色 |

### TTS 可用音色

| 音色 | 描述 |
|------|------|
| `Cherry` | 芊悦 · 阳光亲切女声 |
| `Serena` | 苏瑶 · 温柔小姐姐 |
| `Maia` | 四月 · 知性女声 |
| `Stella` | 少女阿月 · 甜美女声 |
| `Ethan` | 晨煦 · 阳光温暖男声 |
| `Kai` | 凯 · 质感男声 |
| `Neil` | 阿闻 · 新闻主持男声 |

## 对话流程

```
用户消息 + 摄像头帧（可选）
    ↓
ChatService 编排
    ├── 有图片 → qwen-vl-plus 视觉分析（~2s）→ 画面描述注入上下文
    └── 无图片 → 跳过视觉
    ↓
qwen-turbo 流式对话 → SSE 逐字输出
```

## 项目结构

```
app/
├── main.py              # FastAPI 入口
├── config.py            # pydantic-settings 配置
├── api/v1/              # API 路由层
│   ├── router.py        # 路由聚合
│   ├── chat.py          # 多模态对话 + SSE 流式
│   ├── vision.py        # 图片分析
│   ├── asr.py           # 语音识别
│   └── tts.py           # 语音合成（返回 base64 + URL）
├── services/
│   └── chat.py          # ChatService 多模态对话编排
├── providers/           # Provider 抽象层
│   ├── base.py          # ABC 基类 + 返回类型
│   ├── mock.py          # Mock 实现（无 API Key 可用）
│   ├── __init__.py      # 工厂函数
│   ├── llm/bailian.py   # 百炼 LLM + Vision Provider
│   ├── asr/baidu.py     # 百度 ASR Provider
│   └── tts/bailian.py   # 百炼 TTS Provider
├── models/              # Pydantic 请求/响应模型
├── core/                # 依赖注入 + 异常体系
├── middleware/           # 中间件（预留）
└── utils/               # 工具模块
    ├── frames.py        # 视频帧处理
    ├── vad.py           # 语音活动检测
    └── cost.py          # 费用估算
```

## 接入真实服务

复制 `.env.example` 为 `.env`，填入 API 凭证：

```env
BAILIAN_API_KEY=sk-xxxxxxxx
BAIDU_API_KEY=xxxxxxxx
BAIDU_SECRET_KEY=xxxxxxxx
```

默认 Provider 已设为 `bailian` + `baidu`，启动即可使用真实服务。

## 视觉优化

- 帧分辨率 240×180，JPEG 质量 0.5，单帧约 4KB
- 视觉分析 `max_tokens=256` 精简短描述
- 前端每 3 秒捕捉一帧，最多缓存 1 帧
- 视觉分析完成前先发 SSE 占位符，前端立即显示 typing 动画
