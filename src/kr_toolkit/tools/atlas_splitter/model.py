from pathlib import Path

from kr_toolkit.mvc import BaseModel

from .config import AtlasSplitterConfig


class Model(BaseModel[AtlasSplitterConfig]):
    """模型。"""

    CONFIG_CLASS = AtlasSplitterConfig

    def get_target_files(self) -> list[Path]:
        """获取要拆分的图集和图集数据文件路径列表。"""
        return self.get_config().target_files

    def set_target_files(self, files: list[Path]) -> None:
        """设置要拆分的图集和图集数据文件路径列表。"""
        self.get_config().target_files = files
        self.emit_changed()

    target_files: list[Path] = property(get_target_files, set_target_files)
    """要拆分的图集和图集数据文件路径列表。"""

    def get_output_dir(self) -> Path:
        """获取输出目录路径。"""
        return self.get_config().output_dir

    def set_output_dir(self, dir: Path) -> None:
        """设置输出目录路径。"""
        self.get_config().output_dir = dir
        self.emit_changed()

    output_dir: Path = property(get_output_dir, set_output_dir)
    """输出目录路径。"""

    def get_output_categorized_sprite(self) -> bool:
        """获取是否输出按照精灵名称分类。"""
        return self.get_config().output_categorized_sprite

    def set_output_categorized_sprite(self, enabled: bool) -> None:
        """设置是否输出按照精灵名称分类。"""
        self.get_config().output_categorized_sprite = enabled
        self.emit_changed()

    output_categorized_sprite: bool = property(
        get_output_categorized_sprite, set_output_categorized_sprite
    )
    """是否输出按照精灵名称分类。"""
