from pathlib import Path

from kr_toolkit.mvc import BaseModel

from .config import LevelConverterConfig
from .constants import OutputFormat


class Model(BaseModel[LevelConverterConfig]):
    """关卡转换器模型。"""

    CONFIG_CLASS = LevelConverterConfig

    def get_target_files(self) -> list[Path]:
        return self.get_config().target_files

    def set_target_files(self, files: list[Path]) -> None:
        self.get_config().target_files = files
        self.emit_changed()

    target_files: list[Path] = property(get_target_files, set_target_files)
    """要转换的关卡 Plist 文件路径列表。"""

    def get_level_name_prefix(self) -> str:
        return self.get_config().level_name_prefix

    def set_level_name_prefix(self, prefix: str) -> None:
        self.get_config().level_name_prefix = prefix
        self.emit_changed()

    level_name_prefix: str = property(get_level_name_prefix, set_level_name_prefix)
    """关卡名称前缀。"""

    def get_level_name_leading_zero(self) -> int:
        return self.get_config().level_name_leading_zero

    def set_level_name_leading_zero(self, count: int) -> None:
        self.get_config().level_name_leading_zero = count
        self.emit_changed()

    level_name_leading_zero: int = property(
        get_level_name_leading_zero, set_level_name_leading_zero
    )
    """关卡名称补零位数。"""

    def get_spawner_delay(self) -> float:
        return self.get_config().spawner_delay

    def set_spawner_delay(self, delay: float) -> None:
        self.get_config().spawner_delay = delay
        self.emit_changed()

    spawner_delay: float = property(get_spawner_delay, set_spawner_delay)
    """生成器延迟。"""

    def get_output_dir(self) -> Path:
        return self.get_config().output_dir

    def set_output_dir(self, directory: Path) -> None:
        self.get_config().output_dir = directory
        self.emit_changed()

    output_dir: Path = property(get_output_dir, set_output_dir)
    """输出目录路径。"""

    def get_format(self) -> OutputFormat:
        return self.get_config().format

    def set_format(self, index: int) -> None:
        self.get_config().format = OutputFormat(index)
        self.emit_changed()

    format: OutputFormat = property(get_format, set_format)
    """输出格式。"""
