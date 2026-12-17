"""反编译器配置数据类。"""

from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass

from kr_toolkit.packages.base_config import BaseConfig


@dataclass
class DecompilerConfig(BaseConfig):
    """反编译器配置。"""

    target_dirs: list[Path] = field(default_factory=list)
    """要反编译的目录列表。"""

    output_dir: Path = Path("")
    """输出目录。"""
