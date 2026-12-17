from PySide6 import QtWidgets

from kr_toolkit.packages.logger import log

from .base_model import BaseModel
from .base_view import BaseView


class BaseController[ModelT: BaseModel, ViewT: BaseView](QtWidgets.QDialog):
    """控制器基类。"""

    model: ModelT
    """模型。"""
    view: ViewT
    """视图。"""

    def __init__(
        self,
        parent: QtWidgets.QWidget,
        model: ModelT,
        view: ViewT,
        window_title: str,
        window_width: int = 500,
        window_height: int = 400,
    ):
        super().__init__(parent)
        self.setWindowTitle(window_title)
        self.resize(window_width, window_height)

        self.model = model
        self.view = view

        v_layout = QtWidgets.QVBoxLayout(self)
        v_layout.addWidget(view)

        self._connect_signals()

        self.refresh_view()

    def on_connect_signals(self, model: ModelT, view: ViewT) -> None:
        """连接信号时触发的回调方法。"""
        ...

    def refresh_view(self) -> None:
        """刷新视图。"""
        self.view.refresh(self.model)

    def request_refresh_view(self) -> None:
        """请求刷新视图。"""
        self.view.request_refresh(self.model)

    def _connect_signals(self) -> None:
        """连接信号。"""
        model: ModelT = self.model
        view: ViewT = self.view
        model.changed.connect(self.request_refresh_view)
        self.on_connect_signals(model, view)
