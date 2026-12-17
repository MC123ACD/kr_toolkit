"""图集拆分器配置数据类。"""

from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass

from kr_toolkit.packages.base_config import BaseConfig


@dataclass
class AtlasSplitterConfig(BaseConfig):
    """图集拆分器配置。"""

    target_files: list[Path] = field(default_factory=list)
    """要拆分的图集和图集数据文件路径列表。"""

    output_dir: Path = Path("")
    """输出目录路径。"""
    output_categorized_sprite: bool = True
    """是否输出按照精灵名称分类。"""
