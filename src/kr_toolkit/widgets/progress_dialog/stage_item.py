from PySide6 import QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager


class StageItem(QtWidgets.QListWidgetItem):
    """阶段项，表示一个处理阶段。"""

    _stage_progress_bar: QtWidgets.QProgressBar
    """阶段进度条。"""

    def __init__(
        self,
        list_widget: QtWidgets.QListWidget | None = None,
        stage_name: str = "",
    ) -> None:
        super().__init__(list_widget)
        self.setText(stage_name)

        widget = QtWidgets.QWidget(list_widget)
        h_layout = QtWidgets.QHBoxLayout(widget)

        h_layout.addStretch()

        self._stage_progress_bar = QtWidgets.QProgressBar(format="%p%")
        self._stage_progress_bar.setFixedWidth(100)
        h_layout.addWidget(self._stage_progress_bar)

        list_widget.setItemWidget(self, widget)

        self.reset()

    def set_stage_progress_bar_value(self, value: int) -> None:
        """设置阶段进度条的进度值。"""
        self._stage_progress_bar.setValue(value)

    def set_stage_progress_bar_maximum(self, maximum: int) -> None:
        """设置阶段进度条的最大值。"""
        self._stage_progress_bar.setMaximum(maximum)

    def set_stage_progress_bar_visible(self, visible: bool) -> None:
        """设置阶段进度条是否可见。"""
        self._stage_progress_bar.setVisible(visible)

    def reset(self) -> None:
        """重置阶段进度。"""
        self.setIcon(icon_manager.get_hourglass_icon())
        self.set_stage_progress_bar_value(0)
        self.set_stage_progress_bar_maximum(0)
        self.set_stage_progress_bar_visible(False)
