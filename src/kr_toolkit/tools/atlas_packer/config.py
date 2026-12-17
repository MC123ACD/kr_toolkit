"""图集打包器配置数据类。"""

from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass
from PySide6.QtCore import QSize

from kr_toolkit.annotations import QSizeAnnotation
from kr_toolkit.constants.path_constants import DataSuffix
from kr_toolkit.packages.base_config import BaseConfig
from kr_toolkit.packages.template_manager import TEMPLATE_DIR

from .constants import ASTCBlockSize, ASTCQuality, OutputFormat, OutputNameFormat


@dataclass
class TemplateConfig:
    """模板配置。"""

    name: str
    """模板名称。"""
    output_suffix: DataSuffix
    """输出后缀名。"""
    file: Path
    """文件路径。"""


@dataclass
class AtlasPackerConfig(BaseConfig):
    """图集打包器配置。"""

    target_dirs: list[Path] = field(default_factory=list)
    """目标目录列表。"""

    sprite_spacing: int = 2
    """精灵间距。"""
    sprite_can_rotate: bool = False
    """精灵是否允许旋转。"""

    atlas_border: int = 3
    """图集边框大小。"""
    atlas_max_size: QSizeAnnotation = field(default_factory=lambda: QSize(4096, 4096))
    """图集最大尺寸。"""
    atlas_add_white_rect: bool = True
    """是否添加白色矩形。"""

    output_dir: Path = Path(".")
    """输出目录。"""

    output_name_format: str = OutputNameFormat.HYPHEN.value
    """输出名称格式。"""
    output_format: OutputFormat = OutputFormat.PNG
    """输出格式。"""
    template_index: int = 0
    """模板索引。"""
    template_configs: list[TemplateConfig] = field(
        default_factory=lambda: [
            TemplateConfig(
                name="LUA",
                output_suffix=DataSuffix.LUA,
                file=TEMPLATE_DIR / "atlas_lua_data.template",
            ),
            TemplateConfig(
                name="GODOT_JSON",
                output_suffix=DataSuffix.JSON,
                file=TEMPLATE_DIR / "atlas_godot_json_data.template",
            ),
        ]
    )
    """模板配置列表。"""
    delete_temporary_png: bool = True
    """是否删除临时 PNG 文件。"""

    astc_quality: ASTCQuality = ASTCQuality.HIGH
    """ASTC 格式质量。"""
    astc_block_size: ASTCBlockSize = ASTCBlockSize._6X6
    """ASTC 格式块大小。"""
