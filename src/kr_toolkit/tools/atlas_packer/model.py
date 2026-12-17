from pathlib import Path

from PySide6 import QtCore

from kr_toolkit.mvc import BaseModel

from .config import AtlasPackerConfig, TemplateConfig
from .constants import ASTCBlockSize, ASTCQuality, OutputFormat


class Model(BaseModel[AtlasPackerConfig]):
    """模型。"""

    CONFIG_CLASS = AtlasPackerConfig

    def get_target_dirs(self) -> list[Path]:
        """获取目标目录。"""
        return self.get_config().target_dirs

    def set_target_dirs(self, dirs: list[Path]) -> None:
        """设置目标目录。"""
        self.get_config().target_dirs = dirs
        self.emit_changed()

    target_dirs: list[Path] = property(get_target_dirs, set_target_dirs)
    """目标目录。"""

    def get_sprite_spacing(self) -> int:
        """获取精灵间距。"""
        return self.get_config().sprite_spacing

    def set_sprite_spacing(self, spacing: int) -> None:
        """设置精灵间距。"""
        self.get_config().sprite_spacing = spacing
        self.emit_changed()

    sprite_spacing: int = property(get_sprite_spacing, set_sprite_spacing)
    """精灵间距。"""

    def get_sprite_can_rotate(self) -> bool:
        """获取精灵是否旋转。"""
        return self.get_config().sprite_can_rotate

    def set_sprite_can_rotate(self, can_rotate: bool) -> None:
        """设置精灵是否旋转。"""
        self.get_config().sprite_can_rotate = can_rotate
        self.emit_changed()

    sprite_can_rotate: bool = property(get_sprite_can_rotate, set_sprite_can_rotate)
    """精灵是否旋转。"""

    def get_atlas_border(self) -> int:
        """获取图集边框。"""
        return self.get_config().atlas_border

    def set_atlas_border(self, border: int) -> None:
        """设置图集边框。"""
        self.get_config().atlas_border = border
        self.emit_changed()

    atlas_border: int = property(get_atlas_border, set_atlas_border)
    """图集边框。"""

    def get_atlas_max_size(self) -> QtCore.QSize:
        """获取图集最大尺寸。"""
        return self.get_config().atlas_max_size

    def set_atlas_max_size(self, max_size: QtCore.QSize) -> None:
        """设置图集最大尺寸。"""
        self.get_config().atlas_max_size = max_size
        self.emit_changed()

    atlas_max_size: QtCore.QSize = property(get_atlas_max_size, set_atlas_max_size)
    """图集最大尺寸。"""

    def get_atlas_add_white_rect(self) -> bool:
        """获取图集是否添加白色矩形。"""
        return self.get_config().atlas_add_white_rect

    def set_atlas_add_white_rect(self, add: bool) -> None:
        """设置图集是否添加白色矩形。"""
        self.get_config().atlas_add_white_rect = add
        self.emit_changed()

    atlas_add_white_rect: bool = property(
        get_atlas_add_white_rect, set_atlas_add_white_rect
    )
    """图集是否添加白色矩形。"""

    def get_output_dir(self) -> Path:
        """获取输出目录。"""
        return self.get_config().output_dir

    def set_output_dir(self, dir: Path) -> None:
        """设置输出目录。"""
        self.get_config().output_dir = dir
        self.emit_changed()

    output_dir: Path = property(get_output_dir, set_output_dir)
    """输出目录。"""

    def get_output_name_format(self) -> str:
        """获取输出名称格式。"""
        return self.get_config().output_name_format

    def set_output_name_format(self, format: str) -> None:
        """设置输出名称格式。"""
        self.get_config().output_name_format = format
        self.emit_changed()

    output_name_format: str = property(get_output_name_format, set_output_name_format)
    """输出名称格式。"""

    def get_output_format(self) -> OutputFormat:
        """获取输出格式。"""
        return self.get_config().output_format

    def set_output_format(self, format: int) -> None:
        """设置输出格式。"""
        self.get_config().output_format = OutputFormat(format)
        self.emit_changed()

    output_format: OutputFormat = property(get_output_format, set_output_format)
    """输出格式。"""

    def get_template_index(self) -> int:
        """获取模板索引。"""
        return self.get_config().template_index

    def set_template_index(self, index: int) -> None:
        """设置模板索引。"""
        self.get_config().template_index = index
        self.emit_changed()

    template_index: int = property(get_template_index, set_template_index)
    """模板索引。"""

    def get_template_configs(self) -> list[TemplateConfig]:
        """获取模板配置。"""
        return self.get_config().template_configs

    def set_template_configs(self, configs: list[TemplateConfig]) -> None:
        """设置模板配置。"""
        self.get_config().template_configs = configs
        self.emit_changed()

    template_configs: list[TemplateConfig] = property(
        get_template_configs, set_template_configs
    )
    """模板配置列表。"""

    def get_delete_temporary_png(self) -> bool:
        """获取是否删除临时 PNG 文件。"""
        return self.get_config().delete_temporary_png

    def set_delete_temporary_png(self, delete: bool) -> None:
        """设置是否删除临时 PNG 文件。"""
        self.get_config().delete_temporary_png = delete
        self.emit_changed()

    delete_temporary_png: bool = property(
        get_delete_temporary_png, set_delete_temporary_png
    )
    """是否删除临时 PNG 文件。"""

    def get_astc_quality(self) -> ASTCQuality:
        """获取 ASTC 质量。"""
        return self.get_config().astc_quality

    def set_astc_quality(self, quality: int) -> None:
        """设置 ASTC 质量。"""
        self.get_config().astc_quality = ASTCQuality(quality)
        self.emit_changed()

    astc_quality: ASTCQuality = property(get_astc_quality, set_astc_quality)
    """ASTC 质量。"""

    def get_astc_block_size(self) -> ASTCBlockSize:
        """获取 ASTC 块大小。"""
        return self.get_config().astc_block_size

    def set_astc_block_size(self, block_size: ASTCBlockSize) -> None:
        """设置 ASTC 块大小。"""
        self.get_config().astc_block_size = ASTCBlockSize(block_size)
        self.emit_changed()

    astc_block_size: ASTCBlockSize = property(get_astc_block_size, set_astc_block_size)
    """ASTC 块大小。"""
