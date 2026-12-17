from pathlib import Path

import i18n
from PySide6 import QtCore, QtWidgets

from kr_toolkit.constants.common_constants import ToolName
from kr_toolkit.constants.path_constants import (
    IMAGE_SUFFIXES_FN_MATCH,
)
from kr_toolkit.mvc import BaseController

from .canvas_view.canvas_view import CanvasView
from .config import ImageMeasurerConfig
from .model import Model
from .view import View


class ImageMeasurerController(BaseController[Model, View]):
    """图像测量器控制器。"""

    def __init__(self, parent: QtWidgets.QWidget) -> None:
        super().__init__(
            parent=parent,
            model=Model(),
            view=View(),
            window_title=i18n.t(ToolName.IMAGE_MEASURER.name),
            window_width=1200,
            window_height=800,
        )

        self._view.show_status(i18n.t("STATUS_BAR_READY"))

    def on_connect_signals(self, model: Model, view: View) -> None:
        view.open_button.clicked.connect(self._open_image)

        view.anchor_spin_box.value_changed.connect(model.set_anchor)
        view.anchor_percent_spin_box.value_changed.connect(
            model.set_anchor_from_percent
        )
        view.anchor_relative_spin_box.value_changed.connect(
            model.set_anchor_from_relative
        )

        view.rect_alignment_to_edges_button.clicked.connect(
            model.rect_alignment_to_edges
        )
        view.rect_spin_box.value_changed.connect(model.set_rect)
        view.rect_relative_spin_box.value_changed.connect(model.set_rect_from_relative)

        view.scale_percent_slider.valueChanged.connect(model.set_scale_from_percent)
        view.scale_percent_spin_box.valueChanged.connect(model.set_scale_from_percent)

        canvas_view: CanvasView = view.canvas_view
        model.image_changed.connect(self._on_image_changed)
        canvas_view.anchor_moved.connect(model.set_anchor)
        canvas_view.rect_drag_started.connect(self._on_rect_drag_started)
        canvas_view.rect_drag_moved.connect(model.set_preview_rect_from_corner)
        canvas_view.rect_drag_finished.connect(self._on_rect_drag_finished)
        canvas_view.zoom_requested.connect(model.apply_scale)

    def _open_image(self) -> None:
        image_path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            i18n.t("SELECT_IMAGE"),
            "",
            IMAGE_SUFFIXES_FN_MATCH,
        )
        if not image_path:
            return

        image_path = Path(image_path)

        self.model.set_image_from_file(image_path)
        self.view.show_status(i18n.t("ALREADY_OPENED_IMAGE", image_path=image_path))

    # region 槽函数
    def _on_image_changed(self) -> None:
        """图像改变时调用。"""
        self.view.canvas_view.set_pixmap(self.model)

    def _on_rect_drag_started(self, position: QtCore.QPoint) -> None:
        """矩形拖动开始时调用。"""
        self.model.preview_rect = QtCore.QRect(position.x(), position.y(), 0, 0)

    def _on_rect_drag_finished(self, position: QtCore.QPoint) -> None:
        """矩形拖动结束时调用。"""
        self.model.set_rect_from_corners(self.model.preview_rect.topLeft(), position)

    # endregion
