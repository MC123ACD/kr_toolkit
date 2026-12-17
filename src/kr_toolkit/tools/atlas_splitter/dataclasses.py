from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image


@dataclass
class Sprite:
    """拆分器结果。"""

    name: str
    """精灵名称。"""
    original_image: Image.Image
    """原始精灵图像。已还原裁剪透明边。"""
    output_dir_name: str
    """输出目录名称。"""


@dataclass
class SplitTask:
    """图集拆分任务。"""

    name: str
    """图集名称。"""
    data_file: Path
    """图集数据文件路径。"""
    atlas_files: dict[str, Path] = field(default_factory=dict)
    """图集中的图集文件列表。"""
