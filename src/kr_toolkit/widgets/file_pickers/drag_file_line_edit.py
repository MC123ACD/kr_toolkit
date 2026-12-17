from enum import StrEnum
from pathlib import Path

from PySide6 import QtCore, QtGui, QtWidgets

from kr_toolkit.utils.string_utils import multi_fnmatch


class DragFileLineEdit(QtWidgets.QLineEdit):
    """拖拽文件路径编辑框。"""

    path_changed = QtCore.Signal(Path)
    """路径改变信号。"""

    class State(StrEnum):
        """状态枚举。"""

        NORMAL = "normal"
        """状态: 正常状态。"""
        DRAG_HOVER = "drag_hover"
        """状态: 拖拽悬停状态。"""

    _is_dir_mode: bool
    """是否为目录模式。"""
    _filter: str
    """文件筛选通配符。"""

    def __init__(
        self,
        parent: QtWidgets.QWidget | None = None,
        is_dir_mode: bool = False,
        filter: str = "*",
    ) -> None:
        placeholder_text: str = f"拖拽{'目录' if is_dir_mode else '文件'}到此处"
        super().__init__(parent, placeholderText=placeholder_text)
        self.setProperty("state", self.State.NORMAL)

        self._is_dir_mode = is_dir_mode
        self._filter = filter

    # region 回调方法
    def dragEnterEvent(self, event: QtGui.QDragEnterEvent) -> None:
        if not event.mimeData().hasUrls():
            return

        self.set_state(self.State.DRAG_HOVER)
        event.acceptProposedAction()

    def dragLeaveEvent(self, event: QtGui.QDragLeaveEvent) -> None:
        self.set_state(self.State.NORMAL)

    def dragMoveEvent(self, event: QtGui.QDragMoveEvent) -> None:
        if not event.mimeData().hasUrls():
            return

        event.acceptProposedAction()

    def dropEvent(self, event: QtGui.QDropEvent) -> None:
        self.set_state(self.State.NORMAL)
        urls: list[QtCore.QUrl] = event.mimeData().urls()
        if not urls:
            return

        path = Path(urls[0].toLocalFile())
        self.set_path(path)
        event.acceptProposedAction()

    # endregion

    def set_state(self, state: State) -> None:
        """设置状态。"""
        self.setProperty("state", state)

        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def get_path(self) -> Path:
        """获取路径。"""
        return Path(self.text())

    def set_path(self, path: Path) -> None:
        """设置路径。"""
        if path == Path("."):
            return

        if self._is_dir_mode:
            if path.is_file():
                return
        else:
            if path.is_dir():
                return

        if not multi_fnmatch(path.name, self._filter):
            return

        self.setText(str(path))
        self._emit_path_changed()

    def _emit_path_changed(self) -> None:
        """发送路径改变信号。"""
        self.path_changed.emit(self.get_path())
