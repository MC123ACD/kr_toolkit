from pathlib import Path

from PySide6 import QtCore

from kr_toolkit.mvc import BaseModel

from .config import ImageProcessorConfig, PresetConfig
from .constants import SizeUnit


class Model(BaseModel[ImageProcessorConfig]):
    """模型。"""

    CONFIG_CLASS = ImageProcessorConfig

    def get_target_dirs(self) -> list[Path]:
        """获取要处理的图像目录列表。"""
        return self.get_config().target_dirs

    def set_target_dirs(self, dirs: list[Path]) -> None:
        """设置要处理的图像目录列表。"""
        self.get_config().target_dirs = dirs
        self.emit_changed()

    target_dirs: list[Path] = property(get_target_dirs, set_target_dirs)
    """要处理的图像目录列表。"""

    def get_preset_index(self) -> int:
        """获取当前选中的预设索引。"""
        return self.get_config().preset_index

    def set_preset_index(self, index: int) -> None:
        """设置当前选中的预设索引。"""
        self.get_config().preset_index = index
        preset: PresetConfig = self.presets[index]

        with QtCore.QSignalBlocker():
            self.size_unit = preset.size_unit
            self.size = QtCore.QSize(preset.size)

            self.sharpen_percent = preset.sharpen_percent
            self.sharpen_radius = preset.sharpen_radius
            self.sharpen_threshold = preset.sharpen_threshold

            self.brightness = preset.brightness

            self.flip_horizontal = preset.flip_horizontal
            self.flip_vertical = preset.flip_vertical

        self.emit_changed()

    preset_index: int = property(get_preset_index, set_preset_index)
    """当前选中的预设索引。"""

    def get_presets(self) -> list[PresetConfig]:
        """获取图像处理预设。"""
        return self.get_config().presets

    def set_presets(self, presets: list[PresetConfig]) -> None:
        """设置图像处理预设。"""
        self.get_config().presets = presets
        self.emit_changed()

    presets: list[PresetConfig] = property(get_presets, set_presets)
    """图像处理预设。"""

    def get_size_unit(self) -> SizeUnit:
        """获取尺寸单位。"""
        return self.get_config().size_unit

    def set_size_unit(self, index: int) -> None:
        """设置尺寸单位。"""
        self.get_config().size_unit = SizeUnit(index)
        self.emit_changed()

    size_unit: SizeUnit = property(get_size_unit, set_size_unit)
    """尺寸单位。"""

    def get_size(self) -> QtCore.QSize:
        """获取目标尺寸。"""
        return self.get_config().size

    def set_size(self, size: QtCore.QSize) -> None:
        """设置目标尺寸。"""
        self.get_config().size = size
        self.emit_changed()

    size: QtCore.QSize = property(get_size, set_size)
    """目标尺寸。"""

    def get_sharpen_percent(self) -> int:
        """获取锐化强度。"""
        return self.get_config().sharpen_percent

    def set_sharpen_percent(self, percent: int) -> None:
        """设置锐化强度。"""
        self.get_config().sharpen_percent = percent
        self.emit_changed()

    sharpen_percent: int = property(get_sharpen_percent, set_sharpen_percent)
    """锐化强度。"""

    def get_sharpen_radius(self) -> float:
        """获取锐化半径。"""
        return self.get_config().sharpen_radius

    def set_sharpen_radius(self, radius: float) -> None:
        """设置锐化半径。"""
        self.get_config().sharpen_radius = radius
        self.emit_changed()

    sharpen_radius: float = property(get_sharpen_radius, set_sharpen_radius)
    """锐化半径。"""

    def get_sharpen_threshold(self) -> int:
        """获取锐化阈值。"""
        return self.get_config().sharpen_threshold

    def set_sharpen_threshold(self, threshold: int) -> None:
        """设置锐化阈值。"""
        self.get_config().sharpen_threshold = threshold
        self.emit_changed()

    sharpen_threshold: int = property(get_sharpen_threshold, set_sharpen_threshold)
    """锐化阈值。"""

    def get_brightness(self) -> float:
        """获取亮度倍率。"""
        return self.get_config().brightness

    def set_brightness(self, brightness: float) -> None:
        """设置亮度倍率。"""
        self.get_config().brightness = brightness
        self.emit_changed()

    brightness: float = property(get_brightness, set_brightness)
    """亮度倍率。"""

    def get_flip_horizontal(self) -> bool:
        """获取是否水平镜像。"""
        return self.get_config().flip_horizontal

    def set_flip_horizontal(self, enabled: bool) -> None:
        """设置是否水平镜像。"""
        self.get_config().flip_horizontal = enabled
        self.emit_changed()

    flip_horizontal: bool = property(get_flip_horizontal, set_flip_horizontal)
    """是否水平镜像。"""

    def get_flip_vertical(self) -> bool:
        """获取是否垂直镜像。"""
        return self.get_config().flip_vertical

    def set_flip_vertical(self, enabled: bool) -> None:
        """设置是否垂直镜像。"""
        self.get_config().flip_vertical = enabled
        self.emit_changed()

    flip_vertical: bool = property(get_flip_vertical, set_flip_vertical)
    """是否垂直镜像。"""

    def get_output_dir(self) -> Path:
        """获取输出目录路径。"""
        return self.get_config().output_dir

    def set_output_dir(self, dir: Path) -> None:
        """设置输出目录路径。"""
        self.get_config().output_dir = dir
        self.emit_changed()

    output_dir: Path = property(get_output_dir, set_output_dir)
    """输出目录路径。"""
