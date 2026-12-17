import i18n
from PySide6 import QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager
from kr_toolkit.constants.common_constants import INT_MAX
from kr_toolkit.mvc import BaseView
from kr_toolkit.widgets import FilePicker, MultiFilePicker, SizeSpinBox

from .constants import SizeUnit
from .model import Model


class View(BaseView):
    """视图。"""

    target_dirs_picker: MultiFilePicker
    """目标图像目录选择器。"""

    preset_combo: QtWidgets.QComboBox
    """预设下拉框。"""

    size_unit_combo: QtWidgets.QComboBox
    """尺寸单位选择器。"""
    size_spin_box: SizeSpinBox
    """目标尺寸旋钮。"""

    sharpen_percent_spin_box: QtWidgets.QSpinBox
    """锐化强度旋钮。"""
    sharpen_radius_spin_box: QtWidgets.QDoubleSpinBox
    """锐化半径旋钮。"""
    sharpen_threshold_spin_box: QtWidgets.QSpinBox
    """锐化阈值旋钮。"""

    brightness_spin_box: QtWidgets.QDoubleSpinBox
    """亮度倍率旋钮。"""

    flip_horizontal_checkbox: QtWidgets.QCheckBox
    """水平镜像复选框。"""
    flip_vertical_checkbox: QtWidgets.QCheckBox
    """垂直镜像复选框。"""

    output_dir_picker: FilePicker
    """输出目录选择器。"""
    start_button: QtWidgets.QPushButton
    """开始处理图像按钮。"""

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(parent)
        self._init_view()

    def _init_view(self) -> None:
        """初始化视图。"""
        v_layout = QtWidgets.QVBoxLayout(self)

        self.target_dirs_picker = MultiFilePicker(
            title="处理的图像文件夹", is_dir_mode=True
        )
        self.register_widget(self.target_dirs_picker)
        v_layout.addWidget(self.target_dirs_picker)

        v_layout.addWidget(self._create_preset_section())

        v_layout.addWidget(self._create_size_section())

        v_layout.addWidget(self._create_sharpen_section())

        v_layout.addWidget(self._create_brightness_section())

        v_layout.addWidget(self._create_flip_section())

        self.output_dir_picker = FilePicker(title="输出目录", is_dir_mode=True)
        self.register_widget(self.output_dir_picker)
        v_layout.addWidget(self.output_dir_picker)

        self.start_button = QtWidgets.QPushButton("开始处理图像")
        self.start_button.setProperty("accent", "true")
        self.start_button.setIcon(icon_manager.get_play_icon())
        v_layout.addWidget(self.start_button)

    def _create_preset_section(self) -> QtWidgets.QGroupBox:
        """创建预设区域。"""
        preset_group = QtWidgets.QGroupBox("预设")
        h_layout = QtWidgets.QHBoxLayout(preset_group)

        h_layout.addWidget(QtWidgets.QLabel("预设:"))
        self.preset_combo = QtWidgets.QComboBox()

        self.register_widget(self.preset_combo)
        h_layout.addWidget(self.preset_combo)
        return preset_group

    def _create_size_section(self) -> QtWidgets.QGroupBox:
        """创建尺寸设置区域。"""
        size_group = QtWidgets.QGroupBox("尺寸")
        h_layout = QtWidgets.QHBoxLayout(size_group)

        h_layout.addWidget(QtWidgets.QLabel("单位:"))
        self.size_unit_combo = QtWidgets.QComboBox()
        for unit in SizeUnit:
            i18n_key: str = f"image_processor.SIZE_UNIT_{unit.name}"
            self.size_unit_combo.addItem(i18n.t(i18n_key), unit)
        self.register_widget(self.size_unit_combo)
        h_layout.addWidget(self.size_unit_combo)

        h_layout.addWidget(QtWidgets.QLabel("尺寸:"))
        self.size_spin_box = SizeSpinBox(
            minimum=1,
            maximum=INT_MAX,
        )
        self.register_widget(self.size_spin_box)
        h_layout.addWidget(self.size_spin_box)

        h_layout.addStretch()
        return size_group

    def _create_sharpen_section(self) -> QtWidgets.QGroupBox:
        """创建锐化设置区域。"""
        sharpen_group = QtWidgets.QGroupBox("锐化")
        h_layout = QtWidgets.QHBoxLayout(sharpen_group)

        h_layout.addWidget(QtWidgets.QLabel("锐化强度:"))
        self.sharpen_percent_spin_box = QtWidgets.QSpinBox(maximum=INT_MAX)
        self.register_widget(self.sharpen_percent_spin_box)
        h_layout.addWidget(self.sharpen_percent_spin_box)

        h_layout.addWidget(QtWidgets.QLabel("锐化半径:"))
        self.sharpen_radius_spin_box = QtWidgets.QDoubleSpinBox(maximum=INT_MAX)
        self.register_widget(self.sharpen_radius_spin_box)
        h_layout.addWidget(self.sharpen_radius_spin_box)

        h_layout.addWidget(QtWidgets.QLabel("锐化阈值:"))
        self.sharpen_threshold_spin_box = QtWidgets.QSpinBox(maximum=INT_MAX)
        self.register_widget(self.sharpen_threshold_spin_box)
        h_layout.addWidget(self.sharpen_threshold_spin_box)

        h_layout.addStretch()
        return sharpen_group

    def _create_brightness_section(self) -> QtWidgets.QGroupBox:
        """创建亮度设置区域。"""
        brightness_group = QtWidgets.QGroupBox("亮度")
        h_layout = QtWidgets.QHBoxLayout(brightness_group)

        h_layout.addWidget(QtWidgets.QLabel("亮度倍率:"))
        self.brightness_spin_box = QtWidgets.QDoubleSpinBox(maximum=INT_MAX)
        self.register_widget(self.brightness_spin_box)
        h_layout.addWidget(self.brightness_spin_box)

        h_layout.addStretch()
        return brightness_group

    def _create_flip_section(self) -> QtWidgets.QGroupBox:
        """创建镜像设置区域。"""
        flip_group = QtWidgets.QGroupBox("镜像")
        h_layout = QtWidgets.QHBoxLayout(flip_group)

        self.flip_horizontal_checkbox = QtWidgets.QCheckBox("水平镜像")
        self.register_widget(self.flip_horizontal_checkbox)
        h_layout.addWidget(self.flip_horizontal_checkbox)

        self.flip_vertical_checkbox = QtWidgets.QCheckBox("垂直镜像")
        self.register_widget(self.flip_vertical_checkbox)
        h_layout.addWidget(self.flip_vertical_checkbox)

        h_layout.addStretch()
        return flip_group

    def on_refresh(self, model: Model) -> None:
        """刷新视图。"""
        with self.block_widgets_signals():
            self.target_dirs_picker.set_paths(model.target_dirs)

            self.preset_combo.clear()
            for preset in model.get_presets():
                i18n_key: str = f"image_processor.PRESET_{preset.name}"
                self.preset_combo.addItem(i18n.t(i18n_key))

            preset_index: int = min(model.preset_index, self.preset_combo.count() - 1)
            self.preset_combo.setCurrentIndex(preset_index)

            self.size_unit_combo.setCurrentIndex(model.size_unit.value)
            self.size_spin_box.set_value(model.size)

            self.sharpen_percent_spin_box.setValue(model.sharpen_percent)
            self.sharpen_radius_spin_box.setValue(model.sharpen_radius)
            self.sharpen_threshold_spin_box.setValue(model.sharpen_threshold)

            self.brightness_spin_box.setValue(model.brightness)

            self.flip_horizontal_checkbox.setChecked(model.flip_horizontal)
            self.flip_vertical_checkbox.setChecked(model.flip_vertical)

            self.output_dir_picker.set_path(model.output_dir)
