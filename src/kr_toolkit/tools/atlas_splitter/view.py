from PySide6 import QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager
from kr_toolkit.constants.path_constants import (
    DATA_SUFFIXES_FN_MATCH,
    IMAGE_SUFFIXES_FN_MATCH,
)
from kr_toolkit.mvc import BaseView
from kr_toolkit.widgets import FilePicker, MultiFilePicker

from .model import Model


class View(BaseView):
    """视图。"""

    # region 属性
    target_files_picker: MultiFilePicker
    """要拆分的图集和图集数据选择器。"""

    output_dir_picker: FilePicker
    """输出目录选择器。"""
    output_categorized_sprite_checkbox: QtWidgets.QCheckBox
    """输出是否根据精灵名称分类复选框。"""

    start_button: QtWidgets.QPushButton
    """开始拆分图集按钮。"""
    # endregion

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(parent)

        self._init_view()

    # region 构建视图
    def _init_view(self) -> None:
        """初始化视图。"""
        v_layout = QtWidgets.QVBoxLayout(self)

        self.target_files_picker = MultiFilePicker(
            title="要拆分的图集和图集数据",
            filter=f"{IMAGE_SUFFIXES_FN_MATCH} {DATA_SUFFIXES_FN_MATCH}",
        )
        self.register_widget(self.target_files_picker)
        v_layout.addWidget(self.target_files_picker)

        self.output_dir_picker = FilePicker(title="输出目录", is_dir_mode=True)
        self.register_widget(self.output_dir_picker)
        v_layout.addWidget(self.output_dir_picker)

        self.output_categorized_sprite_checkbox = QtWidgets.QCheckBox(
            "输出目录根据精灵名称分类"
        )
        self.register_widget(self.output_categorized_sprite_checkbox)
        v_layout.addWidget(self.output_categorized_sprite_checkbox)

        self.start_button = QtWidgets.QPushButton("开始拆分图集")
        self.start_button.setProperty("accent", "true")
        self.start_button.setIcon(icon_manager.get_play_icon())
        v_layout.addWidget(self.start_button)

    # endregion

    def on_refresh(self, model: Model) -> None:
        """
        刷新视图。

        Note:
            - 为了性能请尽量使用 `request_refresh` 方法来刷新视图。
        """
        with self.block_widgets_signals():
            self.target_files_picker.set_paths(model.target_files)
            self.output_dir_picker.set_path(model.output_dir)
            self.output_categorized_sprite_checkbox.setChecked(
                model.output_categorized_sprite
            )
