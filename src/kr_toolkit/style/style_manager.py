from pathlib import Path
from typing import Final

from jinja2 import Template
from PySide6 import QtCore, QtGui, QtWidgets

from kr_toolkit.constants.path_constants import ASSETS_DIR
from kr_toolkit.packages.logger import log

from .themes import *

QSS_DIR = ASSETS_DIR / "qss"
"""QSS 目录。"""
QSS_TEMPLATE: Template = Template(
    "\n\n".join(part.read_text() for part in QSS_DIR.glob("*.qss"))
)
"""QSS 模板。"""


def _build_qss(theme_class: type[Theme]) -> str:
    """将 `Theme` 数据类注入 Jinja2 模板，返回 QSS 字符串。"""
    theme = theme_class.load()

    return QSS_TEMPLATE.render(theme=theme.dump_python())


LIGHT_STYLE_SHEETS: Final[str] = _build_qss(LightTheme)
"""浅色主题样式表。"""
DARK_STYLE_SHEETS: Final[str] = _build_qss(DarkTheme)
"""深色主题样式表。"""


def auto_apply_style_sheets() -> None:
    """自动应用样式表。"""
    app: QtWidgets.QApplication | None = QtWidgets.QApplication.instance()
    if app is None:
        log.error("未初始化应用实例，无法应用样式表")
        return

    scheme = app.styleHints().colorScheme()
    match scheme:
        case QtCore.Qt.ColorScheme.Dark:
            style_sheets = DARK_STYLE_SHEETS
        case _:
            style_sheets = LIGHT_STYLE_SHEETS

    app.setStyleSheet(style_sheets)
