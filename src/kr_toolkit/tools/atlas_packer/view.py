import i18n
from PySide6 import QtCore, QtWidgets

import kr_toolkit.packages.icon_manager as icon_manager
from kr_toolkit.mvc import BaseView
from kr_toolkit.packages.logger import log
from kr_toolkit.widgets import (
    FilePicker,
    MultiFilePicker,
    SizeSpinBox,
)

from .constants import (
    ASTC_BLOCK_SIZE_TO_ARG_MAP,
    ASTCBlockSize,
    ASTCQuality,
    OutputFormat,
    OutputNameFormat,
)
from .model import Model


class View(BaseView):
    """视图。"""

    # region 属性
    target_dirs_picker: MultiFilePicker
    """目标目录选择器。"""

    sprite_spacing_spinbox: QtWidgets.QSpinBox
    """精灵间距旋钮。"""
    sprite_can_rotate_checkbox: QtWidgets.QCheckBox
    """精灵是否允许旋转复选框。"""

    atlas_border_spinbox: QtWidgets.QSpinBox
    """图集边框大小旋钮。"""
    atlas_max_size_spin_box: SizeSpinBox
    """最大图集大小旋钮。"""
    atlas_add_white_rect_checkbox: QtWidgets.QCheckBox
    """图集是否添加白色矩形复选框。"""

    output_dir_picker: FilePicker
    """输出目录选择器。"""
    output_name_format_combo: QtWidgets.QComboBox
    """输出名称格式下拉框。"""
    output_format_combo: QtWidgets.QComboBox
    """输出格式下拉框。"""
    template_combo: QtWidgets.QComboBox
    """模板下拉框。"""
    delete_temporary_png_checkbox: QtWidgets.QCheckBox
    """是否删除临时 PNG 文件复选框。"""

    astc_section: QtWidgets.QGroupBox
    """ASTC 格式设置组。"""
    astc_quality_combo: QtWidgets.QComboBox
    """ASTC 格式质量下拉框。"""
    astc_block_size_combo: QtWidgets.QComboBox
    """ASTC 格式块大小下拉框。"""

    start_button: QtWidgets.QPushButton
    """开始打包图集按钮。"""
    # endregion

    def __init__(self, parent: QtWidgets.QWidget = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(i18n.t("atlas_packer.WINDOW_TITLE"))

        self._init_view()

    # region 构建视图
    def _init_view(self) -> None:
        """初始化视图。"""
        v_layout = QtWidgets.QVBoxLayout(self)

        self.target_dirs_picker = MultiFilePicker(
            title="要打包成图集的目录", is_dir_mode=True
        )
        self.register_widget(self.target_dirs_picker)
        v_layout.addWidget(self.target_dirs_picker)

        v_layout.addWidget(self._create_sprite_options_section())
        v_layout.addWidget(self._create_atlas_options_section())
        v_layout.addWidget(self._create_output_options_section())
        v_layout.addWidget(self._create_astc_section())

        self.start_button = QtWidgets.QPushButton("开始打包图集")
        self.start_button.setProperty("accent", "true")
        self.start_button.setIcon(icon_manager.get_play_icon())
        v_layout.addWidget(self.start_button)

    def _create_sprite_options_section(self) -> QtWidgets.QGroupBox:
        """创建精灵设置区域。"""
        sprite_options_section = QtWidgets.QGroupBox("精灵设置")
        h_layout = QtWidgets.QHBoxLayout(sprite_options_section)

        h_layout.addWidget(QtWidgets.QLabel("精灵间距"))
        self.sprite_spacing_spinbox = QtWidgets.QSpinBox()
        self.register_widget(self.sprite_spacing_spinbox)
        h_layout.addWidget(self.sprite_spacing_spinbox)

        self.sprite_can_rotate_checkbox = QtWidgets.QCheckBox("允许精灵旋转")
        self.register_widget(self.sprite_can_rotate_checkbox)
        h_layout.addWidget(self.sprite_can_rotate_checkbox)

        h_layout.addStretch()

        return sprite_options_section

    def _create_atlas_options_section(self) -> QtWidgets.QGroupBox:
        """创建图集设置区域。"""
        atlas_options_section = QtWidgets.QGroupBox("图集设置")
        h_layout = QtWidgets.QHBoxLayout(atlas_options_section)

        h_layout.addWidget(QtWidgets.QLabel("图集边框大小"))
        self.atlas_border_spinbox = QtWidgets.QSpinBox()
        self.register_widget(self.atlas_border_spinbox)
        h_layout.addWidget(self.atlas_border_spinbox)

        h_layout.addWidget(QtWidgets.QLabel("图集最大尺寸"))
        self.atlas_max_size_spin_box = SizeSpinBox(
            suffix="px",
            minimum=512,
            maximum=4096,
            single_step=4,
        )
        self.register_widget(self.atlas_max_size_spin_box)
        h_layout.addWidget(self.atlas_max_size_spin_box)

        self.atlas_add_white_rect_checkbox = QtWidgets.QCheckBox("添加白色矩形")
        self.register_widget(self.atlas_add_white_rect_checkbox)
        h_layout.addWidget(self.atlas_add_white_rect_checkbox)

        h_layout.addStretch()

        return atlas_options_section

    def _create_output_options_section(self) -> QtWidgets.QGroupBox:
        """创建输出设置区域。"""
        output_options_section = QtWidgets.QGroupBox("输出设置")
        v_layout = QtWidgets.QVBoxLayout(output_options_section)

        self.output_dir_picker = FilePicker(title="输出目录", is_dir_mode=True)
        self.register_widget(self.output_dir_picker)
        v_layout.addWidget(self.output_dir_picker)

        h_layout = QtWidgets.QHBoxLayout()

        h_layout.addWidget(QtWidgets.QLabel("输出名称格式"))
        self.output_name_format_combo = QtWidgets.QComboBox(editable=True)
        self.register_widget(self.output_name_format_combo)
        h_layout.addWidget(self.output_name_format_combo)

        h_layout.addWidget(QtWidgets.QLabel("输出格式"))
        self.output_format_combo = QtWidgets.QComboBox()
        for format in OutputFormat:
            self.output_format_combo.addItem(format.name.lower(), format)
        self.register_widget(self.output_format_combo)
        h_layout.addWidget(self.output_format_combo)

        h_layout.addWidget(QtWidgets.QLabel("模板"))
        self.template_combo = QtWidgets.QComboBox()
        self.register_widget(self.template_combo)
        h_layout.addWidget(self.template_combo)

        self.delete_temporary_png_checkbox = QtWidgets.QCheckBox("删除临时PNG文件")
        self.register_widget(self.delete_temporary_png_checkbox)
        h_layout.addWidget(self.delete_temporary_png_checkbox)

        h_layout.addStretch()
        v_layout.addLayout(h_layout)

        return output_options_section

    def _create_astc_section(self) -> QtWidgets.QGroupBox:
        """创建 ASTC 格式设置区域。"""
        self.astc_section = QtWidgets.QGroupBox("ASTC 格式设置")
        self.register_widget(self.astc_section)
        h_layout = QtWidgets.QHBoxLayout(self.astc_section)

        h_layout.addWidget(QtWidgets.QLabel("输出质量"))
        astc_quality_combo = QtWidgets.QComboBox()
        astc_quality_combo.setToolTip(i18n.t("atlas_packer.ASTC_QUALITY_TOOLTIP"))
        self.astc_quality_combo = astc_quality_combo
        for quality in ASTCQuality:
            i18n_key: str = f"atlas_packer.ASTC_QUALITY_{quality.name}"
            astc_quality_combo.addItem(i18n.t(i18n_key), quality)

            index = astc_quality_combo.count() - 1
            tooltip_i18n_key: str = f"atlas_packer.ASTC_QUALITY_TOOLTIP_{quality.name}"
            astc_quality_combo.setItemData(
                index, i18n.t(tooltip_i18n_key), QtCore.Qt.ItemDataRole.ToolTipRole
            )
        self.register_widget(astc_quality_combo)
        h_layout.addWidget(astc_quality_combo)

        h_layout.addWidget(QtWidgets.QLabel("块大小"))
        self.astc_block_size_combo = QtWidgets.QComboBox()
        for block_size in ASTCBlockSize:
            self.astc_block_size_combo.addItem(
                ASTC_BLOCK_SIZE_TO_ARG_MAP[block_size], block_size
            )
        self.register_widget(self.astc_block_size_combo)
        h_layout.addWidget(self.astc_block_size_combo)

        h_layout.addStretch()
        return self.astc_section

    # endregion

    def on_refresh(self, model: Model) -> None:
        """
        刷新视图。

        Node:
            - 为了性能请尽量使用 `request_refresh` 方法来刷新视图。
        """
        with self.block_widgets_signals():
            self.target_dirs_picker.set_paths(model.target_dirs)

            self.sprite_can_rotate_checkbox.setChecked(model.sprite_can_rotate)
            self.sprite_spacing_spinbox.setValue(model.sprite_spacing)

            self.atlas_border_spinbox.setValue(model.atlas_border)
            self.atlas_max_size_spin_box.set_value(model.atlas_max_size)
            self.atlas_add_white_rect_checkbox.setChecked(model.atlas_add_white_rect)

            self.output_dir_picker.set_path(model.output_dir)

            self.output_name_format_combo.clear()
            for format in OutputNameFormat:
                self.output_name_format_combo.addItem(format.value)
            self.output_name_format_combo.setCurrentText(model.output_name_format)

            self.output_format_combo.setCurrentIndex(model.output_format.value)

            self.template_combo.clear()
            for config in model.template_configs:
                i18n_key: str = f"atlas_packer.TEMPLATE_{config.name}"
                self.template_combo.addItem(i18n.t(i18n_key))

            template_index: int = min(
                model.template_index, self.template_combo.count() - 1
            )
            self.template_combo.setCurrentIndex(template_index)

            self.delete_temporary_png_checkbox.setVisible(
                model.output_format != OutputFormat.PNG
            )
            self.delete_temporary_png_checkbox.setChecked(model.delete_temporary_png)

            self.astc_section.setVisible(model.output_format == OutputFormat.ASTC)
            self.astc_quality_combo.setCurrentIndex(model.astc_quality.value)
            self.astc_block_size_combo.setCurrentIndex(model.astc_block_size.value)
