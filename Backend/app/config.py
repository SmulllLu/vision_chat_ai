from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False

    # Bailian (阿里云百炼) - LLM + Vision + TTS
    bailian_api_key: str = ""
    bailian_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    bailian_tts_url: str = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"

    # Baidu (百度智能云) - ASR
    baidu_api_key: str = ""
    baidu_secret_key: str = ""
    baidu_asr_url: str = "https://vop.baidu.com/server_api"
    baidu_asr_format: str = "pcm"
    baidu_asr_rate: int = 16000

    # Qiniu (保留，后续可用于文件存储)
    qiniu_access_key: str = ""
    qiniu_secret_key: str = ""

    # Provider selection
    vision_provider: str = "bailian"
    asr_provider: str = "baidu"
    tts_provider: str = "bailian"
    llm_provider: str = "bailian"

    # Model names
    vision_model: str = "qwen-vl-plus"    # Qwen VL Plus (多模态视觉)
    llm_model: str = "qwen-turbo"         # Qwen Turbo (更快的对话)
    tts_model: str = "qwen3-tts-flash"    # Qwen3-TTS Flash
    tts_voice: str = "Cherry"             # 默认音色

    # Vision
    max_frames_per_request: int = 10
    frame_interval_seconds: float = 2.0
    frame_max_width: int = 640
    frame_max_height: int = 480

    # Audio
    audio_sample_rate: int = 16000
    audio_channels: int = 1
    vad_energy_threshold: float = 0.01
    vad_silence_duration: float = 1.5

    # Cost control
    max_session_tokens: int = 100000
    max_session_cost_cny: float = 5.0
    enable_cost_tracking: bool = True

    # Rate limiting
    rate_limit_enabled: bool = True
    rate_limit_max_requests: int = 60
    rate_limit_window_seconds: int = 60


@lru_cache
def get_settings() -> Settings:
    return Settings()
