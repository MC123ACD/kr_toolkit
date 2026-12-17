from typing import TYPE_CHECKING

import i18n
from PySide6 import QtCore, QtGui, QtWidgets

from kr_toolkit.mvc import BaseView
from kr_toolkit.widgets import (
    PointFSpinBox,
    PointSpinBox,
    RectSpinBox,
)

if TYPE_CHECKING:
    from kr_toolkit.widgets import BaseMultiSpinBox
    from .model import Model

from .canvas_view.canvas_view import CanvasView
from .constants import MAX_SCALE, MIN_SCALE


class View(BaseView):
    """锚点测量器视图。"""

    # region 属性
    open_button: QtWidgets.QPushButton
    """打开图像按钮。"""

    anchor_group: QtWidgets.QGroupBox
    """锚点组。"""
    anchor_spin_box: PointSpinBox
    """锚点旋钮。"""
    anchor_percent_spin_box: PointFSpinBox
    """锚点百分比旋钮。"""
    anchor_relative_spin_box: PointSpinBox
    """相对锚点旋钮。"""

    rect_group: QtWidgets.QGroupBox
    """矩形组。"""
    rect_alignment_to_edges_button: QtWidgets.QPushButton
    """矩形对齐到边缘按钮。"""
    rect_spin_box: RectSpinBox
    """矩形旋钮。"""
    rect_relative_spin_box: RectSpinBox
    """相对矩形旋钮。"""

    middle_content_section: QtWidgets.QWidget
    """中间内容区域。"""
    canvas_view: CanvasView
    """图像画布视图。"""
    image_size_label: QtWidgets.QLabel
    """图像大小标签。"""
    cursor_position_label: QtWidgets.QLabel
    """鼠标位置标签。"""
    scale_percent_slider: QtWidgets.QSlider
    """缩放百分比滑块。"""
    scale_percent_spin_box: QtWidgets.QSpinBox
    """缩放百分比旋钮。"""

    status_bar: QtWidgets.QStatusBar
    """状态栏。"""
    # endregion

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)

        self._init_view()

        self.canvas_view.cursor_moved.connect(self._on_cursor_moved)

    # region 构建视图
    def _init_view(self) -> None:
        """初始化视图。"""
        main_layout = QtWidgets.QVBoxLayout(self)

        content_widget = QtWidgets.QWidget()
        content_h_layout = QtWidgets.QHBoxLayout(content_widget)

        content_h_layout.addWidget(self._create_left_content_section())

        content_h_layout.addWidget(self._create_middle_content_section())

        main_layout.addWidget(content_widget)

        self.status_bar = QtWidgets.QStatusBar()
        self.register_widget(self.status_bar)
        main_layout.addWidget(self.status_bar)

        self._spin_boxes = [
            self.anchor_spin_box,
            self.anchor_percent_spin_box,
            self.anchor_relative_spin_box,
            self.rect_spin_box,
            self.rect_relative_spin_box,
        ]

    def _create_left_content_section(self) -> QtWidgets.QWidget:
        """创建左侧内容区域。"""
        left_content_section = QtWidgets.QWidget()

        v_layout = QtWidgets.QVBoxLayout(left_content_section)

        self.open_button = QtWidgets.QPushButton(i18n.t("OPEN_IMAGE"))
        self.open_button.setToolTip(i18n.t("OPEN_IMAGE_TOOLTIP"))
        self.register_widget(self.open_button)
        v_layout.addWidget(self.open_button)

        v_layout.addWidget(self._create_anchor_group())

        v_layout.addWidget(self._create_rect_group())

        v_layout.addStretch()

        return left_content_section

    def _create_anchor_group(self) -> QtWidgets.QGroupBox:
        """创建锚点组。"""
        self.anchor_group = QtWidgets.QGroupBox(i18n.t("ANCHOR"))
        self.register_widget(self.anchor_group)
        v_layout = QtWidgets.QVBoxLayout(self.anchor_group)

        self.anchor_spin_box = PointSpinBox(text=i18n.t("ANCHOR"), suffix="px")
        self.register_widget(self.anchor_spin_box)
        v_layout.addWidget(self.anchor_spin_box)

        self.anchor_percent_spin_box = PointFSpinBox(
            text=i18n.t("ANCHOR_PERCENT"),
            suffix="%",
            minimum=0.0,
            maximum=100.0,
            single_step=0.01,
        )
        self.register_widget(self.anchor_percent_spin_box)
        v_layout.addWidget(self.anchor_percent_spin_box)

        self.anchor_relative_spin_box = PointSpinBox(
            text=i18n.t("ANCHOR_RELATIVE"), suffix="px"
        )
        self.register_widget(self.anchor_relative_spin_box)
        v_layout.addWidget(self.anchor_relative_spin_box)

        return self.anchor_group

    def _create_rect_group(self) -> QtWidgets.QGroupBox:
        """创建矩形组。"""
        self.rect_group = QtWidgets.QGroupBox(i18n.t("RECT"))
        self.register_widget(self.rect_group)
        v_layout = QtWidgets.QVBoxLayout(self.rect_group)

        self.rect_alignment_to_edges_button = QtWidgets.QPushButton(
            i18n.t("RECT_ALIGNMENT_TO_EDGES")
        )
        self.register_widget(self.rect_alignment_to_edges_button)
        v_layout.addWidget(self.rect_alignment_to_edges_button)

        self.rect_spin_box = RectSpinBox(text=i18n.t("RECT"), suffix="px")
        self.register_widget(self.rect_spin_box)
        v_layout.addWidget(self.rect_spin_box)

        self.rect_relative_spin_box = RectSpinBox(
            text=i18n.t("RECT_RELATIVE"), suffix="px"
        )
        self.register_widget(self.rect_relative_spin_box)
        v_layout.addWidget(self.rect_relative_spin_box)

        return self.rect_group

    def _create_middle_content_section(self) -> QtWidgets.QWidget:
        """创建中间内容区域。"""
        self.middle_content_section = QtWidgets.QWidget()
        self.register_widget(self.middle_content_section)
        middle_content_layout = QtWidgets.QVBoxLayout(self.middle_content_section)

        self.canvas_view = CanvasView()
        self.register_widget(self.canvas_view)
        middle_content_layout.addWidget(self.canvas_view)

        middle_content_layout.addWidget(self._create_canvas_bottom_part())

        return self.middle_content_section

    def _create_canvas_bottom_part(self) -> QtWidgets.QWidget:
        """创建画布底部部分。"""
        canvas_bottom_part = QtWidgets.QWidget()
        h_layout = QtWidgets.QHBoxLayout(canvas_bottom_part)

        self.image_size_label = QtWidgets.QLabel("0x0")
        self.register_widget(self.image_size_label)
        h_layout.addWidget(self.image_size_label)

        h_layout.addStretch()

        self.cursor_position_label = QtWidgets.QLabel("X:0, Y:0")
        self.register_widget(self.cursor_position_label)
        self.cursor_position_label.setFixedWidth(100)
        h_layout.addWidget(self.cursor_position_label)

        maximum = int(MAX_SCALE * 100)
        minimum = int(MIN_SCALE * 100)
        self.scale_percent_slider = QtWidgets.QSlider(
            QtCore.Qt.Orientation.Horizontal, minimum=minimum, maximum=maximum
        )
        self.register_widget(self.scale_percent_slider)
        self.scale_percent_slider.setFixedWidth(200)
        h_layout.addWidget(self.scale_percent_slider)

        self.scale_percent_spin_box = QtWidgets.QSpinBox(
            minimum=minimum, maximum=maximum, suffix="%"
        )
        self.register_widget(self.scale_percent_spin_box)
        h_layout.addWidget(self.scale_percent_spin_box)

        return canvas_bottom_part

    # endregion

    def on_refresh(self, model: Model) -> None:
        """
        刷新视图。

        Node:
            - 为了性能请尽量使用 `request_refresh` 方法。
        """
        if model.image is None:
            self._set_content_enabled(False)
            return

        self._set_content_enabled(True)
        self.image_size_label.setText(f"{model.image.width}x{model.image.height}")

        self._set_spin_ranges(model)
        self._set_values(model)

        self.canvas_view.refresh(model)

    def _set_spin_ranges(self, model: Model) -> None:
        """设置旋钮范围。"""
        for spin in (self.anchor_spin_box, self.rect_spin_box):
            spin.set_range(model.point_maximum.x(), model.point_maximum.y())

        for spin in (self.anchor_relative_spin_box, self.rect_relative_spin_box):
            spin.set_range_from_tuple(model.relative_x_range)

        self.rect_spin_box.set_w_maximum(model.rect_size_maximum.width())
        self.rect_spin_box.set_h_maximum(model.rect_size_maximum.height())

    def _set_values(self, model: Model) -> None:
        """设置所有值。"""
        with self.block_widgets_signals():
            self.anchor_spin_box.set_value(model.anchor)
            self.anchor_percent_spin_box.set_value(model.anchor_percent)
            self.anchor_relative_spin_box.set_value(model.anchor_relative)

            self.rect_spin_box.set_value(model.rect)
            self.rect_relative_spin_box.set_value(model.rect_relative)

            self.scale_percent_slider.setValue(model.scale_percent)
            self.scale_percent_spin_box.setValue(model.scale_percent)

    def show_status(self, message: str) -> None:
        """显示状态消息。"""
        self.status_bar.showMessage(message)

    def _set_content_enabled(self, enabled: bool) -> None:
        """设置内容是否启用。"""
        for group in (
            self.anchor_group,
            self.rect_group,
            self.middle_content_section,
        ):
            group.setEnabled(enabled)

    # region 槽函数
    def _on_cursor_moved(self, position: QtCore.QPoint) -> None:
        self.cursor_position_label.setText(f"X: {position.x()}, Y: {position.y()}")

    # endregion
