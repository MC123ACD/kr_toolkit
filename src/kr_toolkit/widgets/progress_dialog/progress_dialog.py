from pathlib import Path

import i18n
from PySide6 import QtCore, QtGui, QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager

from .stage_item import StageItem


class ProgressDialog(QtWidgets.QDialog):
    """进度条对话框，用于显示处理进度和取消按钮。"""

    canceled = QtCore.Signal()
    """当用户点击取消按钮时发出。"""

    # region 属性
    _item_progress: int = 0
    """当前项目的进度。"""
    _stage_index: int = 0
    """当前阶段的索引。"""
    _stage_progress: int = 0
    """当前阶段的进度。"""

    _item_progress_bar: QtWidgets.QProgressBar
    """项目进度条。"""
    _item_name_label: QtWidgets.QLabel
    """项目名称标签。"""
    _stage_list_widget: QtWidgets.QListWidget
    """阶段列表。"""
    _info_text_label: QtWidgets.QLabel
    """信息文本标签。"""
    _cancel_button: QtWidgets.QPushButton
    """取消按钮。"""

    # endregion

    def __init__(
        self,
        stage_names: list[str],
        parent: QtWidgets.QWidget | None = None,
    ) -> None:
        super().__init__(parent, modal=True)
        self.setWindowFlags(
            self.windowFlags() & ~QtCore.Qt.WindowType.WindowCloseButtonHint
        )
        self.setWindowTitle(i18n.t("progress_dialog.WINDOW_TITLE"))

        v_layout = QtWidgets.QVBoxLayout(self)

        v_layout.addWidget(self._create_top_section())

        self._stage_list_widget = QtWidgets.QListWidget(self)
        self._stage_list_widget.setSelectionMode(
            QtWidgets.QListWidget.SelectionMode.NoSelection
        )
        v_layout.addWidget(self._stage_list_widget)
        for stage_name in stage_names:
            self.add_stage(stage_name)

        v_layout.addWidget(self._create_bottom_section())

    def _create_top_section(self) -> QtWidgets.QWidget:
        """创建顶部布局。"""
        top_section = QtWidgets.QWidget(self)
        v_layout = QtWidgets.QVBoxLayout(top_section)

        self._item_progress_bar = QtWidgets.QProgressBar(value=0, format="%p%")
        v_layout.addWidget(self._item_progress_bar)

        self._item_name_label = QtWidgets.QLabel(self)
        self._item_name_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        v_layout.addWidget(self._item_name_label)

        return top_section

    def _create_bottom_section(self) -> QtWidgets.QWidget:
        """创建底部布局。"""
        bottom_section = QtWidgets.QWidget(self)
        h_layout = QtWidgets.QHBoxLayout(bottom_section)

        self._info_text_label = QtWidgets.QLabel(
            i18n.t("progress_dialog.INFO_TEXT"), self
        )
        self._info_text_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        h_layout.addWidget(self._info_text_label, stretch=1)

        self._cancel_button = QtWidgets.QPushButton(
            i18n.t("progress_dialog.CANCEL_BUTTON_TEXT"), self
        )
        self._cancel_button.setToolTip(i18n.t("progress_dialog.CANCEL_BUTTON_TOOLTIP"))
        self._cancel_button.clicked.connect(self.cancel)
        h_layout.addWidget(self._cancel_button)

        self._close_button = QtWidgets.QPushButton(
            i18n.t("progress_dialog.CLOSE_BUTTON_TEXT"), self
        )
        self._close_button.setToolTip(i18n.t("progress_dialog.CLOSE_BUTTON_TOOLTIP"))
        self._close_button.setVisible(False)
        self._close_button.clicked.connect(self.close)
        h_layout.addWidget(self._close_button)

        return bottom_section

    def keyPressEvent(self, event: QtGui.QKeyEvent):
        if event.key() == QtCore.Qt.Key.Key_Escape:
            event.ignore()
            return

        super().keyPressEvent(event)

    # region 公开方法
    def cancel(self) -> None:
        """
        取消处理。

        Note:
            此方法不会关闭进度对话框，后续需要手动关闭。
        """
        self.set_info_text(i18n.t("progress_dialog.INFO_CANCELING_TEXT"))
        self.setEnabled(False)
        self.canceled.emit()

    def set_info_text(self, info_text: str) -> None:
        """设置信息文本。"""
        self._info_text_label.setText(info_text)

    def add_stage(self, stage_name: str) -> None:
        """添加阶段。"""
        item = StageItem(self._stage_list_widget, stage_name)
        self._stage_list_widget.addItem(item)

    def get_stage(self, stage_index: int) -> StageItem:
        """获取阶段。"""
        return self._stage_list_widget.item(stage_index)

    def get_current_stage(self) -> StageItem:
        """获取当前阶段。"""
        return self.get_stage(self._stage_index)

    def start(self, total_items: int) -> None:
        """开始处理。"""
        self._item_progress_bar.setMaximum(total_items)

    def item_process_start(self, item_name: str) -> None:
        """开始处理一个项目。"""
        self.reset_stages()
        self._item_name_label.setText(item_name)

    def item_process_finish(self) -> None:
        """完成处理一个项目。"""
        self._item_progress += 1
        self._item_progress_bar.setValue(self._item_progress)

    def stage_process_start(self, total_stage_progress: int) -> None:
        """开始处理一个阶段。"""
        stage: StageItem = self.get_current_stage()
        stage.setIcon(icon_manager.get_loader_icon())
        self._stage_progress = 0
        stage.set_stage_progress_bar_value(0)
        stage.set_stage_progress_bar_maximum(total_stage_progress)
        stage.set_stage_progress_bar_visible(True)

    def stage_process_finish(self) -> None:
        """完成处理一个阶段。"""
        stage: StageItem = self.get_current_stage()
        stage.setIcon(icon_manager.get_check_icon())
        self._stage_index += 1

    def progress_stage(self) -> None:
        """进展阶段进度。"""
        self._stage_progress += 1
        self.get_current_stage().set_stage_progress_bar_value(self._stage_progress)

    def finish(self) -> None:
        """完成处理。"""
        self.set_info_text(i18n.t("progress_dialog.FINISHED_TEXT"))
        self._cancel_button.setVisible(False)
        self._close_button.setVisible(True)

    def reset_stages(self) -> None:
        """重置阶段进度。"""
        self._stage_index = 0
        for stage_index in range(self._stage_list_widget.count()):
            self.reset_stage(stage_index)

    def reset_stage(self, stage_index: int) -> None:
        """重置当前阶段进度。"""
        stage: StageItem = self.get_stage(stage_index)
        stage.reset()

    # endregion
