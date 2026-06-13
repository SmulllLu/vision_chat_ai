"""视频帧处理工具"""

import base64
from io import BytesIO

from PIL import Image


def resize_frame(image_data: bytes, max_width: int = 640, max_height: int = 480) -> bytes:
    """缩放图片帧到指定最大尺寸，保持宽高比，返回 JPEG 字节"""
    img = Image.open(BytesIO(image_data))
    img = img.convert("RGB")
    width, height = img.size
    if width > max_width or height > max_height:
        ratio = min(max_width / width, max_height / height)
        new_size = (int(width * ratio), int(height * ratio))
        img = img.resize(new_size, Image.LANCZOS)
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def frame_to_base64(image_data: bytes) -> str:
    """将图片字节转为 base64 字符串"""
    return base64.b64encode(image_data).decode("utf-8")


def frames_to_base64(frames: list[bytes]) -> list[str]:
    """批量帧转 base64"""
    return [frame_to_base64(f) for f in frames]
