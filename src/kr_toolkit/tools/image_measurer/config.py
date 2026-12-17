"""图像测量器配置数据类。"""

from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass
from PySide6 import QtCore
from PySide6.QtGui import QKeySequence

from kr_toolkit.annotations import (
    QKeySequenceAnnotation,
    QPointAnnotation,
    QRectAnnotation,
)
from kr_toolkit.packages.base_config import BaseConfig


@dataclass
class KeysConfig:
    """快捷键配置。"""

    canvas_move: QKeySequenceAnnotation = field(
        default_factory=lambda: QKeySequence("Space")
    )
    """画布移动按键。"""
    rect_drag: QKeySequenceAnnotation = field(
        default_factory=lambda: QKeySequence("Shift")
    )
    """矩形拖拽按键。"""


@dataclass
class ImageMeasurerConfig(BaseConfig):
    """图像测量器配置。"""

    keys: KeysConfig = field(default_factory=KeysConfig)
    """快捷键配置。"""

    image_file: Path = Path("")
    """图像文件路径。"""
    scale: float = 1.0
    """图像缩放比例。"""
    anchor: QPointAnnotation = field(default_factory=lambda: QtCore.QPoint(0, 0))
    """锚点。"""
    rect: QRectAnnotation = field(default_factory=lambda: QtCore.QRect(0, 0, 0, 0))
    """无单位矩形。"""
