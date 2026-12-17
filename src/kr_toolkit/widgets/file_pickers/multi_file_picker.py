from pathlib import Path

from PySide6 import QtCore, QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager

from .base_file_picker import BaseFilePicker
from .drag_file_list_widget.drag_file_list_widget import DragFileListWidget


class MultiFilePicker(BaseFilePicker):
    """多文件选择器控件。"""

    path_changed = QtCore.Signal(list)
    """
    路径列表改变信号。
    
    Args:
        1 (list[Path]): 改变后的路径列表。
    """

    _is_dir_mode: bool
    """是否为目录模式。"""
    _filter: str
    """文件筛选通配符。"""
    _title: str
    """标题。"""

    _drag_file_list_widget: DragFileListWidget
    """拖拽文件列表控件。"""

    def __init__(
        self,
        parent: QtWidgets.QWidget | None = None,
        title: str = "多文件选择器",
        is_dir_mode: bool = False,
        filter: str = "*",
    ):
        super().__init__(parent, is_dir_mode, filter)

        self._title = title

        v_layout = QtWidgets.QVBoxLayout(self)

        v_layout.addLayout(self._create_button_section())

        self._drag_file_list_widget = DragFileListWidget(self, is_dir_mode, filter)
        self._drag_file_list_widget.path_changed.connect(self.path_changed)

        v_layout.addWidget(self._drag_file_list_widget)

    def _create_button_section(self) -> QtWidgets.QHBoxLayout:
        h_layout = QtWidgets.QHBoxLayout()

        title_label = QtWidgets.QLabel(self._title)
        h_layout.addWidget(title_label, stretch=1)

        add_item_button = QtWidgets.QPushButton(flat=True)
        add_item_button.setToolTip("添加文件")
        add_item_button.setIcon(icon_manager.get_file_plus_corner_icon())
        add_item_button.clicked.connect(self._browse_file)
        h_layout.addWidget(add_item_button)

        clear_button = QtWidgets.QPushButton(flat=True)
        clear_button.setToolTip("清空所有路径")
        clear_button.setIcon(icon_manager.get_trash_icon())
        clear_button.clicked.connect(self.clear_paths)
        h_layout.addWidget(clear_button)

        return h_layout

    def on_browsed(self, paths: list[Path]) -> None:
        self.add_paths(paths)

    def get_paths(self) -> list[Path]:
        """获取列表框中所有路径。"""
        return self._drag_file_list_widget.get_paths()

    def set_paths(self, paths: list[Path]) -> None:
        """设置列表框中的所有路径。"""
        self._drag_file_list_widget.set_paths(paths)

    def add_path(self, path: Path) -> None:
        """添加路径到列表框。"""
        self._drag_file_list_widget.add_path(path)

    def add_paths(self, paths: list[Path]) -> None:
        """添加路径到列表框。"""
        self._drag_file_list_widget.add_paths(paths)

    def remove_path(self, path: Path) -> None:
        """移除路径从列表框。"""
        self._drag_file_list_widget.remove_path(path)

    def remove_selected(self) -> None:
        """移除选中项。"""
        self._drag_file_list_widget.remove_selected()

    def clear_paths(self) -> None:
        """清空列表框中的所有路径。"""
        self._drag_file_list_widget.clear_paths()
