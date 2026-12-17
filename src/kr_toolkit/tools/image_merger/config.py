"""图像合并器配置数据类。"""

from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass

from kr_toolkit.packages.base_config import BaseConfig


@dataclass
class ImageMergerConfig(BaseConfig):
    """图像合并器配置。"""

    target_dirs: list[Path] = field(default_factory=list)
    """要合并的图像目录列表，第一个目录提供底图。"""

    output_dir: Path = Path("")
    """输出目录。"""
