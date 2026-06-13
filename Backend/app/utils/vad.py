"""简单 VAD（Voice Activity Detection）— 基于能量阈值"""

import numpy as np


def detect_speech(audio_samples: np.ndarray, threshold: float = 0.01) -> bool:
    """检测音频片段是否包含语音

    Args:
        audio_samples: float32 numpy array, 范围 [-1, 1]
        threshold: 能量阈值，高于此值视为有语音

    Returns:
        True 如果能量超过阈值（有人说话），否则 False
    """
    if len(audio_samples) == 0:
        return False
    rms = np.sqrt(np.mean(audio_samples.astype(np.float64) ** 2))
    return float(rms) > threshold
