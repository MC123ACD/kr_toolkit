from enum import StrEnum
from pathlib import Path

from PySide6 import QtCore, QtGui, QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager
from kr_toolkit.utils.string_utils import multi_fnmatch

from .path_item import PathItem


class DragFileListWidget(QtWidgets.QListWidget):
    """拖拽路径列表控件。"""

    class State(StrEnum):
        """状态枚举。"""

        NORMAL = "normal"
        """状态: 正常状态。"""
        DRAG_HOVER = "drag_hover"
        """状态: 拖拽悬停状态。"""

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
    _placeholder_text: str
    """列表框占位符文本。"""
    _has_path_set: set[Path]
    """已添加的路径集合。"""

    def __init__(
        self,
        parent: QtWidgets.QWidget | None = None,
        is_dir_mode: bool = False,
        filter: str = "*",
        placeholder_text: str = "",
    ) -> None:
        self._placeholder_text = (
            placeholder_text or f"拖拽{'目录' if is_dir_mode else '文件'}到此处"
        )
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setTextElideMode(QtCore.Qt.TextElideMode.ElideLeft)
        self.setProperty("state", self.State.NORMAL)

        self._is_dir_mode = is_dir_mode
        self._filter = filter
        self._has_path_set = set()

    # region 回调方法
    def paintEvent(self, event: QtGui.QPaintEvent) -> None:
        super().paintEvent(event)

        with QtGui.QPainter(self.viewport()) as painter:
            painter.save()
            painter.setFont(self.font())

            rect: QtCore.QRect = self.contentsRect()

            if self.count() == 0:
                painter.setPen(self.palette().color(QtGui.QPalette.ColorRole.Text))

                painter.drawText(
                    rect, QtCore.Qt.AlignmentFlag.AlignCenter, self._placeholder_text
                )

            painter.restore()

    def dragEnterEvent(self, event: QtGui.QDragEnterEvent) -> None:
        if not event.mimeData().hasUrls():
            return

        self.set_state(self.State.DRAG_HOVER)
        event.acceptProposedAction()
        self.viewport().update()

    def dragLeaveEvent(self, event: QtGui.QDragLeaveEvent) -> None:
        self.set_state(self.State.NORMAL)
        self.viewport().update()

    def dragMoveEvent(self, event: QtGui.QDragMoveEvent) -> None:
        if not event.mimeData().hasUrls():
            return

        event.acceptProposedAction()

    def dropEvent(self, event: QtGui.QDropEvent) -> None:
        self.set_state(self.State.NORMAL)
        with QtCore.QSignalBlocker(self):
            for url in event.mimeData().urls():
                path = Path(url.toLocalFile())
                self.add_path(path)
        self._emit_path_changed()

        event.acceptProposedAction()
        self.viewport().update()

    # endregion

    # region 公开方法
    def set_state(self, state: State) -> None:
        """设置状态。"""
        self.setProperty("state", state)

        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def get_paths(self) -> list[Path]:
        """获取列表框中所有路径。"""
        paths: list[Path] = []

        for item_index in range(self.count()):
            item: PathItem = self.item(item_index)
            paths.append(item.data(QtCore.Qt.ItemDataRole.UserRole))

        return paths

    def set_paths(self, paths: list[Path]) -> None:
        """设置列表框中的所有路径。"""
        with QtCore.QSignalBlocker(self):
            self.clear_paths()
            for path in paths:
                self.add_path(path)

        self._emit_path_changed()

    def add_path(self, path: Path) -> None:
        """添加路径到列表框。"""
        if path in self._has_path_set:
            return

        if self._is_dir_mode:
            if path.is_file():
                return
        else:
            if path.is_dir():
                return

        if not multi_fnmatch(path.name, self._filter):
            return

        item = PathItem(path, self)
        item.remove_button.clicked.connect(lambda: self.remove_path(path))
        self.addItem(item)
        self.sortItems()
        self._has_path_set.add(path)
        self._emit_path_changed()

    def add_paths(self, paths: list[Path]) -> None:
        """添加路径到列表框。"""
        with QtCore.QSignalBlocker(self):
            for path in paths:
                self.add_path(path)

        self._emit_path_changed()

    def remove_path(self, path: Path) -> None:
        """从列表框中移除路径。"""
        items: list[PathItem] = self.findItems(
            str(path), QtCore.Qt.MatchFlag.MatchExactly
        )
        self.takeItem(self.row(items[0]))
        self._has_path_set.remove(path)

    def remove_selected(self) -> None:
        """移除选中项。"""
        for item in self.selectedItems():
            path = item.data(QtCore.Qt.ItemDataRole.UserRole)
            self.remove_path(path)

    def clear_paths(self) -> None:
        """清空列表框。"""
        self.clear()
        self._has_path_set.clear()
        self._emit_path_changed()

    # endregion

    def _emit_path_changed(self) -> None:
        """触发路径改变信号。"""
        self.path_changed.emit(self.get_paths())
