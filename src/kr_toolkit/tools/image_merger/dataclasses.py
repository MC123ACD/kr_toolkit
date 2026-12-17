from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image


@dataclass
class ImageData:
    """图像数据。"""

    file: Path
    """图像文件。"""
    image: Image.Image
    """图像。"""
