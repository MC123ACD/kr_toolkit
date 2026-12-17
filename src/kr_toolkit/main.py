import sys
import traceback
from types import TracebackType

import i18n
from PySide6 import QtWidgets

import kr_toolkit.packages.logger as logger
from kr_toolkit.config import AppConfig
from kr_toolkit.constants.path_constants import ASSETS_DIR
from kr_toolkit.main_window import MainWindow
from kr_toolkit.packages.logger import LogLevel, log
from kr_toolkit.style import auto_apply_style_sheets
from kr_toolkit.tools import *
from kr_toolkit.utils.common_utils import is_packaged


def excepthook(
    exception_type: type[BaseException],
    exception_value: BaseException,
    exception_traceback: TracebackType | None,
) -> None:
    """异常钩子函数，用于处理未捕获的异常。"""
    match exception_value:
        case KeyboardInterrupt():
            log.error("忽略用户主动中断异常")
            return

    exception_str: str = "".join(
        traceback.format_exception(exception_type, exception_value, exception_traceback)
    )
    log.error(exception_str)
    QtWidgets.QMessageBox.critical(None, "错误", f"发生未捕获错误:\n{exception_str}")


def _init_logger(config: AppConfig) -> None:
    """初始化日志记录器。"""
    log_level: LogLevel = (
        config.log_release_level if is_packaged() else config.log_debug_level
    )
    logger.init_logger(log_level, config.log_file_level)
    log.info(
        f"初始化日志记录器: level={log_level.name} file_level={config.log_file_level.name}"
    )


def _init_i18n(config: AppConfig) -> None:
    """初始化 i18n。"""
    i18n.load_path.append(str(ASSETS_DIR / "translations"))
    i18n.set("locale", config.language)
    log.info(f"初始化 i18n: language={config.language.name}")


def _init_app(config: AppConfig) -> None:
    """初始化应用。"""
    app = QtWidgets.QApplication(sys.argv)

    auto_apply_style_sheets()

    main_window = MainWindow(config)
    main_window.show()
    sys.exit(app.exec())


def main() -> None:
    sys.excepthook = excepthook
    config = AppConfig.load()

    _init_logger(config)
    _init_i18n(config)
    _init_app(config)


if __name__ == "__main__":
    main()
