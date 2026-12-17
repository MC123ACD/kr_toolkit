from pathlib import Path

from kr_toolkit.mvc import BaseModel

from .config import AnimationConverterConfig


class Model(BaseModel[AnimationConverterConfig]):
    """模型。"""

    CONFIG_CLASS = AnimationConverterConfig

    def get_target_files(self) -> list[Path]:
        """获取要转换的动画 Plist 文件路径列表。"""
        return self.get_config().target_files

    def set_target_files(self, files: list[Path]) -> None:
        """设置要转换的动画 Plist 文件路径列表。"""
        self.get_config().target_files = files
        self.emit_changed()

    target_files: list[Path] = property(get_target_files, set_target_files)
    """要转换的动画 Plist 文件路径列表。"""

    def get_output_dir(self) -> Path:
        """获取输出目录路径。"""
        return self.get_config().output_dir

    def set_output_dir(self, dir: Path) -> None:
        """设置输出目录路径。"""
        self.get_config().output_dir = dir
        self.emit_changed()

    output_dir: Path = property(get_output_dir, set_output_dir)
    """输出目录路径。"""
