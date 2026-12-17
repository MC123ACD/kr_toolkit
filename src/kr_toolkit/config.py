"""程序配置数据类。"""

from pydantic.dataclasses import dataclass

from kr_toolkit.packages.base_config import BaseConfig
from kr_toolkit.packages.i18n import Language
from kr_toolkit.packages.logger import LogLevel


@dataclass
class AppConfig(BaseConfig):
    """程序配置。"""

    version: str = "1.0.0"
    """程序版本。"""
    log_release_level: LogLevel = LogLevel.INFO
    """发布版日志级别。"""
    log_debug_level: LogLevel = LogLevel.DEBUG
    """调试版日志级别。"""
    log_file_level: LogLevel = LogLevel.DEBUG
    """日志文件级别。"""
    language: Language = Language.ZH_CN
    """语言。"""
