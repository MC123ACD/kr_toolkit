from PySide6 import QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager
from kr_toolkit.mvc import BaseView
from kr_toolkit.widgets import FilePicker, MultiFilePicker

from .constants import OUTPUTFORMAT_TO_STR, OutputFormat
from .model import Model


class View(BaseView):
    """关卡转换器视图。"""

    target_files_picker: MultiFilePicker

    level_name_prefix_edit: QtWidgets.QLineEdit
    level_name_leading_zero_spin_box: QtWidgets.QSpinBox
    spawner_delay_spin_box: QtWidgets.QDoubleSpinBox

    output_dir_picker: FilePicker
    format_combo: QtWidgets.QComboBox
    start_button: QtWidgets.QPushButton

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(parent)
        self._init_view()

    def _init_view(self) -> None:
        v_layout = QtWidgets.QVBoxLayout(self)

        self.target_files_picker = MultiFilePicker(
            title="要转换的关卡Plist文件", filter="*.plist"
        )
        self.register_widget(self.target_files_picker)
        v_layout.addWidget(self.target_files_picker)

        v_layout.addWidget(self._create_option_section())

        self.output_dir_picker = FilePicker(title="输出目录", is_dir_mode=True)
        self.register_widget(self.output_dir_picker)
        v_layout.addWidget(self.output_dir_picker)

        self.start_button = QtWidgets.QPushButton("开始转换关卡数据")
        self.start_button.setProperty("accent", "true")
        self.start_button.setIcon(icon_manager.get_play_icon())
        v_layout.addWidget(self.start_button)

    def _create_option_section(self) -> QtWidgets.QGroupBox:
        option_group = QtWidgets.QGroupBox("转换选项")
        form_layout = QtWidgets.QFormLayout(option_group)

        self.level_name_prefix_edit = QtWidgets.QLineEdit()
        self.register_widget(self.level_name_prefix_edit)
        form_layout.addRow("关卡名前缀:", self.level_name_prefix_edit)

        self.level_name_leading_zero_spin_box = QtWidgets.QSpinBox(maximum=10)
        self.register_widget(self.level_name_leading_zero_spin_box)
        form_layout.addRow("关卡编号补零位数:", self.level_name_leading_zero_spin_box)

        self.spawner_delay_spin_box = QtWidgets.QDoubleSpinBox(maximum=9999)
        self.spawner_delay_spin_box.setDecimals(2)
        self.register_widget(self.spawner_delay_spin_box)
        form_layout.addRow("刷怪器额外延迟:", self.spawner_delay_spin_box)

        self.format_combo = QtWidgets.QComboBox()
        for output_format in OutputFormat:
            self.format_combo.addItem(OUTPUTFORMAT_TO_STR[output_format], output_format)
        self.register_widget(self.format_combo)
        form_layout.addRow("输出格式:", self.format_combo)

        return option_group

    def on_refresh(self, model: Model) -> None:
        with self.block_widgets_signals():
            self.target_files_picker.set_paths(model.target_files)

            self.level_name_prefix_edit.setText(model.level_name_prefix)
            self.level_name_leading_zero_spin_box.setValue(
                model.level_name_leading_zero
            )
            self.spawner_delay_spin_box.setValue(model.spawner_delay)

            self.output_dir_picker.set_path(model.output_dir)
            self.format_combo.setCurrentIndex(model.format.value)
