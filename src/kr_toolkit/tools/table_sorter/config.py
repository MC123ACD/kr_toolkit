"""表格排序器配置数据类。"""

from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass

from kr_toolkit.packages.base_config import BaseConfig


@dataclass
class TableSorterConfig(BaseConfig):
    """表格排序器配置。"""

    target_files: list[Path] = field(default_factory=list)
    """要排序的 Lua 文件路径列表。"""

    output_dir: Path = Path("")
    """输出目录。"""
