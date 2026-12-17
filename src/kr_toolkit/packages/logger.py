"""日志记录器模块。"""

import logging
from datetime import datetime
from enum import IntEnum
from pathlib import Path

from kr_toolkit.constants.path_constants import APP_USER_DIR


class LogLevel(IntEnum):
    """日志级别枚举。"""

    CRITICAL = logging.CRITICAL
    """日志级别: 致命错误。"""
    ERROR = logging.ERROR
    """日志级别: 错误。"""
    WARNING = logging.WARNING
    """日志级别: 警告。"""
    INFO = logging.INFO
    """日志级别: 信息。"""
    DEBUG = logging.DEBUG
    """日志级别: 调试。"""
    NOTSET = logging.NOTSET
    """日志级别: 未设置。"""


log: logging.Logger = logging.getLogger(__name__)
"""日志记录器。"""


FORMATTER_FORMAT: str = (
    "[%(asctime)s][%(levelname)s][%(module)s:%(funcName)s] %(message)s"
)
"""格式化字符串。"""


def init_logger(
    log_level: LogLevel = LogLevel.INFO,
    log_file_level: LogLevel = LogLevel.DEBUG,
) -> None:
    """初始化日志记录器。"""
    _init_stream_handler(log_level)
    _init_file_handler(log_file_level)

    log.setLevel(log_level)


def _init_stream_handler(
    log_level: LogLevel = LogLevel.INFO,
) -> None:
    """初始化流日志记录器。"""
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(
        logging.Formatter(
            FORMATTER_FORMAT,
            "%H:%M:%S",
        )
    )
    stream_handler.setLevel(log_level)
    log.addHandler(stream_handler)


def _init_file_handler(
    log_file_level: LogLevel = LogLevel.DEBUG,
) -> None:
    """初始化文件日志记录器。"""
    log_save_dir: Path = APP_USER_DIR / "logs"
    log_save_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    log_file: Path = log_save_dir / f"{now.strftime('%Y-%m-%dT%H_%M_%S')}.log"

    logs: list[Path] = list(log_save_dir.glob("*.log"))
    if len(logs) >= 20:
        file_times: dict[float, Path] = {f.stat().st_mtime: f for f in logs}
        oldest: Path = file_times[min(file_times.keys())]
        oldest.unlink()

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(
        logging.Formatter(
            FORMATTER_FORMAT,
            "%Y-%m-%d %H:%M:%S",
        )
    )
    file_handler.setLevel(log_file_level)
    log.addHandler(file_handler)
