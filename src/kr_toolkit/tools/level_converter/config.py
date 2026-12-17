"""关卡转换器配置数据类。"""

from dataclasses import field
from pathlib import Path

from pydantic.dataclasses import dataclass

from kr_toolkit.packages.base_config import BaseConfig

from .constants import OutputFormat


@dataclass
class LevelConverterConfig(BaseConfig):
    """关卡转换器配置。"""

    target_files: list[Path] = field(default_factory=list)
    """要转换的关卡 Plist 文件列表。"""

    level_name_prefix: str = "4"
    """关卡名前缀。"""
    level_name_leading_zero: int = 2
    """关卡编号补零位数。"""
    spawner_delay: float = 1.4
    """刷怪器额外延迟。"""

    output_dir: Path = Path("")
    """输出目录。"""
    format: OutputFormat = OutputFormat.KR5
    """输出格式。"""
