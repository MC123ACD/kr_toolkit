from pathlib import Path

from kr_toolkit.mvc import BaseModel

from .config import ImageMergerConfig


class Model(BaseModel[ImageMergerConfig]):
    """模型。"""

    CONFIG_CLASS = ImageMergerConfig

    def get_target_dirs(self) -> list[Path]:
        """获取要合并的图像目录列表。"""
        return self.get_config().target_dirs

    def set_target_dirs(self, dirs: list[Path]) -> None:
        """设置要合并的图像目录列表。"""
        self.get_config().target_dirs = dirs
        self.emit_changed()

    target_dirs: list[Path] = property(get_target_dirs, set_target_dirs)
    """要合并的图像目录列表。"""

    def get_output_dir(self) -> Path:
        """获取输出目录路径。"""
        return self.get_config().output_dir

    def set_output_dir(self, dir: Path) -> None:
        """设置输出目录路径。"""
        self.get_config().output_dir = dir
        self.emit_changed()

    output_dir: Path = property(get_output_dir, set_output_dir)
    """输出目录路径。"""
