from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass
from PySide6 import QtCore

from kr_toolkit.annotations import (
    QMarginsAnnotation,
    QPointAnnotation,
    QSizeAnnotation,
)
from kr_toolkit.constants.path_constants import ImageSuffix


@dataclass
class Sprite:
    """精灵数据类。"""

    index: int
    """精灵索引。"""
    name: str
    """精灵名称。"""
    file: Path
    """精灵文件路径。"""
    relative_atlas_dir_path: Path
    """精灵文件相对图集目录路径。"""
    hash_key: bytes
    """精灵哈希键值。"""
    size: QSizeAnnotation
    """精灵尺寸。"""
    original_size: QSizeAnnotation
    """精灵原始尺寸。"""
    rect: QSizeAnnotation
    """精灵矩形信息。"""
    trim_margins: QMarginsAnnotation
    """精灵裁剪信息。"""
    rotated: bool = False
    """是否旋转 90 度。"""
    position: QPointAnnotation = field(default_factory=lambda: QtCore.QPoint(0, 0))
    """精灵在图集中的位置。"""
    sprite_aliases: list[SpriteAlias] = field(default_factory=list)
    """精灵别名列表。"""


@dataclass
class SpriteAlias:
    """精灵别名数据类。"""

    name: str
    """精灵名称。"""
    file: Path
    """精灵文件路径。"""
    relative_atlas_dir_path: Path
    """精灵文件相对图集目录路径。"""


@dataclass
class AtlasData:
    """图集数据类。"""

    name: str
    """图集名称。"""
    filename: str
    """图集文件名。"""
    output_suffix: ImageSuffix
    """输出文件后缀。"""
    sprites: list[Sprite]
    """包含的精灵的数据列表。"""
    size: QSizeAnnotation = field(default_factory=lambda: QtCore.QSize(0, 0))
    """图集尺寸。"""
    trim_margins: QMarginsAnnotation = field(
        default_factory=lambda: QtCore.QMargins(0, 0, 0, 0)
    )
    """图集裁剪信息。"""


@dataclass
class AtlasDataBundle:
    """图集数据包类。"""

    name: str
    """图集名称。"""
    atlas_data_list: list[AtlasData] = field(default_factory=list)
    """图集数据列表。"""
