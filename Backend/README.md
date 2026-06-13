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
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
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

## 项目结构

```
app/
├── main.py              # FastAPI 入口
├── config.py            # pydantic-settings 配置
├── api/v1/              # API 路由层
│   ├── router.py        # 路由聚合
│   ├── chat.py          # 多模态对话
│   ├── vision.py        # 图片分析
│   ├── asr.py           # 语音识别
│   └── tts.py           # 语音合成
├── services/
│   └── chat.py          # ChatService 对话编排
├── providers/           # Provider 抽象层
│   ├── base.py          # ABC 基类
│   ├── mock.py          # Mock 实现
│   ├── __init__.py      # 工厂函数
│   ├── llm/bailian.py   # 百炼 LLM + Vision
│   ├── asr/baidu.py     # 百度 ASR
│   └── tts/bailian.py   # 百炼 TTS
├── models/              # Pydantic 数据模型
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
