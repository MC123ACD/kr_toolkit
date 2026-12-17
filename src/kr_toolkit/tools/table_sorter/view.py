from PySide6 import QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager
from kr_toolkit.mvc import BaseView
from kr_toolkit.widgets import FilePicker, MultiFilePicker

from .model import Model


class View(BaseView):
    """视图。"""

    target_files_picker: MultiFilePicker
    """要排序的 Lua 文件选择器。"""
    output_dir_picker: FilePicker
    """输出目录选择器。"""
    start_button: QtWidgets.QPushButton
    """开始排序表格按钮。"""

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(parent)
        self._init_view()

    def _init_view(self) -> None:
        """初始化视图。"""
        v_layout = QtWidgets.QVBoxLayout(self)

        self.target_files_picker = MultiFilePicker(
            title="排序的Lua文件", filter="*.lua"
        )
        self.register_widget(self.target_files_picker)
        v_layout.addWidget(self.target_files_picker)

        self.output_dir_picker = FilePicker(title="输出目录", is_dir_mode=True)
        self.register_widget(self.output_dir_picker)
        v_layout.addWidget(self.output_dir_picker)

        self.start_button = QtWidgets.QPushButton("开始排序表格")
        self.start_button.setProperty("accent", "true")
        self.start_button.setIcon(icon_manager.get_play_icon())
        v_layout.addWidget(self.start_button)

    def on_refresh(self, model: Model) -> None:
        """刷新视图。"""
        with self.block_widgets_signals():
            self.target_files_picker.set_paths(model.target_files)
            self.output_dir_picker.set_path(model.output_dir)
