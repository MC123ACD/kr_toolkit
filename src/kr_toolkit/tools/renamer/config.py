"""重命名器配置数据类。"""

from dataclasses import field

from pydantic.dataclasses import dataclass
from PySide6.QtCore import QSize

from kr_toolkit.annotations import QSizeAnnotation
from kr_toolkit.packages.base_config import BaseConfig


@dataclass
class RenamerConfig(BaseConfig):
    """重命名器配置。"""

    drag_threshold: int = 5
    """拖拽交换判定阈值。"""
    thumbnail_size: QSizeAnnotation = field(default_factory=lambda: QSize(96, 96))
    """缩略图尺寸。"""
