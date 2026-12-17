from dataclasses import dataclass
from pathlib import Path

from PIL import Image


@dataclass
class ProcessTask:
    """图像处理任务。"""

    file: Path = Path("")
    """图像文件路径。"""
    image: Image.Image = None
    """图像对象。"""
