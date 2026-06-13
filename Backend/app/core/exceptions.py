from pydantic import BaseModel


class APIError(BaseModel):
    code: str
    message: str
    details: dict | None = None


class ProviderError(Exception):
    """Provider 层通用异常"""

    def __init__(self, message: str, provider: str, cause: Exception | None = None):
        super().__init__(message)
        self.provider = provider
        self.cause = cause


class ProviderAuthError(ProviderError):
    """API 认证错误"""

    pass


class ProviderQuotaError(ProviderError):
    """配额/额度超限"""

    pass


class ProviderRateLimitError(ProviderError):
    """请求频率超限"""

    pass


class ASRError(ProviderError):
    """语音识别错误"""

    pass


class TTSError(ProviderError):
    """语音合成错误"""

    pass
