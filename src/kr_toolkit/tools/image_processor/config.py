"""图像处理器配置数据类。"""

from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass
from PySide6.QtCore import QSize

from kr_toolkit.annotations import QSizeAnnotation
from kr_toolkit.packages.base_config import BaseConfig

from .constants import SizeUnit


@dataclass
class PresetConfig:
    """图像处理预设。"""

    name: str = ""
    """预设名称。"""

    size_unit: SizeUnit = SizeUnit.PERCENT
    """尺寸单位。"""
    size: QSizeAnnotation = field(default_factory=lambda: QSize(100, 100))
    """尺寸。"""

    sharpen_percent: int = 0
    """锐化强度。"""
    sharpen_radius: float = 0.0
    """锐化半径。"""
    sharpen_threshold: int = 0
    """锐化阈值。"""

    brightness: float = 1.0
    """亮度倍率。"""

    flip_horizontal: bool = False
    """是否水平镜像。"""
    flip_vertical: bool = False
    """是否垂直镜像。"""


@dataclass
class ImageProcessorConfig(BaseConfig):
    """图像处理器配置。"""

    target_dirs: list[Path] = field(default_factory=list)
    """要处理的图像目录列表。"""

    preset_index: int = 0
    """当前选中的预设索引。"""
    presets: list[PresetConfig] = field(
        default_factory=lambda: [
            PresetConfig(name="DEFAULT"),
            PresetConfig(
                name="SCALE_0.71%",
                size=QSize(71, 71),
                sharpen_percent=15,
                sharpen_radius=1.0,
                sharpen_threshold=1,
                brightness=0.98,
            ),
        ]
    )
    """预设列表。"""

    size_unit: SizeUnit = SizeUnit.PERCENT
    """尺寸单位。"""
    size: QSizeAnnotation = field(default_factory=lambda: QSize(100, 100))
    """尺寸。"""

    sharpen_percent: int = 0
    """锐化强度。"""
    sharpen_radius: float = 0.0
    """锐化半径。"""
    sharpen_threshold: int = 0
    """锐化阈值。"""

    brightness: float = 1.0
    """亮度倍率。"""

    flip_horizontal: bool = False
    """是否水平镜像。"""
    flip_vertical: bool = False
    """是否垂直镜像。"""

    output_dir: Path = Path("")
    """输出目录。"""
