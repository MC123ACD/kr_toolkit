from pathlib import Path

from PySide6 import QtCore, QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager

from .base_file_picker import BaseFilePicker
from .drag_file_line_edit import DragFileLineEdit


class FilePicker(BaseFilePicker):
    """单文件选择器控件。"""

    path_changed = QtCore.Signal(Path)
    """路径改变信号。

    Args:
        1 (Path): 改变后的文件路径。
    """

    _is_dir_mode: bool
    """是否为目录模式。"""
    _filter: str
    """文件筛选通配符。"""

    _drag_file_line_edit: DragFileLineEdit
    """拖拽文件输入框。"""

    def __init__(
        self,
        parent: QtWidgets.QWidget | None = None,
        title: str = "文件选择器",
        is_dir_mode: bool = False,
        filter: str = "*",
    ) -> None:
        super().__init__(parent, is_dir_mode, filter)

        h_layout = QtWidgets.QHBoxLayout(self)

        title_label = QtWidgets.QLabel(title)
        h_layout.addWidget(title_label)

        self._drag_file_line_edit = DragFileLineEdit(self, is_dir_mode, filter)
        self._drag_file_line_edit.path_changed.connect(self.path_changed)
        h_layout.addWidget(self._drag_file_line_edit)

        browse_button = QtWidgets.QPushButton(flat=True)
        browse_button.setIcon(icon_manager.get_file_plus_corner_icon())
        browse_button.setToolTip("浏览文件")
        browse_button.clicked.connect(self._browse_file)
        h_layout.addWidget(browse_button)

    def on_browsed(self, paths: list[Path]) -> None:
        if not paths:
            return

        self.set_path(paths[0])

    def get_path(self) -> Path:
        """获取路径。"""
        return self._drag_file_line_edit.get_path()

    def set_path(self, path: Path) -> None:
        """设置路径。"""
        self._drag_file_line_edit.set_path(path)
