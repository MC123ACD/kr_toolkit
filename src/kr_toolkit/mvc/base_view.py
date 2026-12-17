from contextlib import contextmanager
from typing import Any

from PySide6 import QtCore, QtWidgets

from .base_model import BaseModel


class BaseView(QtWidgets.QWidget):
    """视图基类。"""

    _widgets: list[QtWidgets.QWidget]
    """视图中的控件列表。"""
    _has_refresh_requested: bool = False
    """是否有刷新请求。"""

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(parent)

        self._widgets = []

    def on_refresh(self, model: BaseModel) -> None:
        """刷新视图调用的回调方法。"""
        ...

    def refresh(self, model: BaseModel) -> None:
        """刷新视图。"""
        self.on_refresh(model)

    def request_refresh(self, model: BaseModel) -> None:
        """请求在下一帧刷新视图。"""
        if self._has_refresh_requested:
            return

        self._has_refresh_requested = True
        QtCore.QTimer.singleShot(0, lambda: self._on_request_refresh(model))

    def register_widget(self, widget: QtWidgets.QWidget) -> None:
        """注册控件到视图中。"""
        self._widgets.append(widget)

    @contextmanager
    def block_widgets_signals(self) -> Any:
        """阻塞所有注册的控件的信号。"""
        for widget in self._widgets:
            widget.blockSignals(True)

        try:
            yield
        except Exception:
            raise
        finally:
            for widget in self._widgets:
                widget.blockSignals(False)

    def _on_request_refresh(self, model: BaseModel) -> None:
        self._has_refresh_requested = False
        self.refresh(model)
