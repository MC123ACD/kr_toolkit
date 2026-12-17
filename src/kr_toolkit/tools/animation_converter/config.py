"""动画转换器配置数据类。"""

from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass

from kr_toolkit.packages.base_config import BaseConfig


@dataclass
class AnimationConverterConfig(BaseConfig):
    """动画转换器配置。"""

    target_files: list[Path] = field(default_factory=list)
    """要转换的动画 Plist 文件路径列表。"""

    output_dir: Path = Path("")
    """输出目录。"""
