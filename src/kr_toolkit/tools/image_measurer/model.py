import math
from pathlib import Path

from PIL import Image
from PySide6 import QtCore, QtGui

from kr_toolkit.mvc import BaseModel
from kr_toolkit.packages.logger import log
from kr_toolkit.utils.common_utils import clamp
from kr_toolkit.utils.widget_utils import pil_image_to_pixmap

from .config import ImageMeasurerConfig
from .constants import MAX_SCALE, MIN_SCALE


class Model(BaseModel[ImageMeasurerConfig]):
    """
    锚点测量器模型。

    负责保存测量状态并执行几何计算，不涉及任何界面控件。
    """

    CONFIG_CLASS = ImageMeasurerConfig

    image_changed = QtCore.Signal()
    """当图像改变时发出。"""

    # region 属性
    pixmap: QtGui.QPixmap | None = None
    """加载的图像的 `QPixmap`。"""

    relative_x_range: tuple[int, int] = (0, 0)
    """相对 X 轴范围。"""
    relative_y_range: tuple[int, int] = (0, 0)
    """相对 Y 轴范围。"""
    position_maximum = QtCore.QPoint(0, 0)
    """位置最大值。"""

    anchor_percent = QtCore.QPointF(0.0, 0.0)
    """锚点百分比。"""
    anchor_relative = QtCore.QPoint(0, 0)
    """锚点相对位置。"""

    rect_size_maximum = QtCore.QSize(0, 0)
    """矩形大小最大值。"""
    rect_relative = QtCore.QRect(0, 0, 0, 0)
    """矩形相对位置。"""

    scale_percent: int = 0
    """缩放百分比。"""
    # endregion

    def get_image(self) -> Image.Image | None:
        """获取加载的图像。"""
        return self._image

    def set_image(self, image: Image.Image) -> None:
        """设置图像，并将锚点、矩形与缩放重置为初始状态。"""
        self._image = image
        self.pixmap = pil_image_to_pixmap(image)
        image_width = image.width
        image_height = image.height
        self.relative_origin = QtCore.QPoint(image_width // 2, image_height // 2)
        self.point_maximum = QtCore.QPoint(image_width, image_height)

        with QtCore.QSignalBlocker(self):
            self.scale = 1.0
            self.rect = QtCore.QRect(0, 0, 0, 0)
            self.anchor = self.relative_origin

        self.emit_changed()
        self.image_changed.emit()

    _image: Image.Image | None = None
    """加载的图像实际值。。"""
    image: Image.Image | None = property(get_image, set_image)
    """加载的图像。"""

    def set_image_from_file(self, image_file: Path) -> None:
        """设置文件路径的图像。"""
        with Image.open(image_file) as image:
            image = image.convert("RGBA")

        self.image = image
        self.get_config().image_file = image_file

    def clamp_point_to_maximum(self, point: QtCore.QPoint) -> QtCore.QPoint:
        """将点位限制在最大范围内。"""
        return QtCore.QPoint(
            clamp(point.x(), 0, self.point_maximum.x()),
            clamp(point.y(), 0, self.point_maximum.y()),
        )

    # region 缩放
    def get_scale(self) -> float:
        """获取图像缩放比例。"""
        return self.get_config().scale

    def set_scale(self, new_scale: float) -> None:
        """设置缩放比例。"""
        new_scale = self.clamp_scale(new_scale)
        self.get_config().scale = new_scale
        self.scale_percent = self.scale_to_percent(new_scale)
        self.emit_changed()

    scale: float = property(get_scale, set_scale)
    """图像缩放比例。"""

    def scale_to_percent(self, scale: float) -> int:
        """缩放比例转换到缩放百分比。"""
        return math.ceil(scale * 100.0)

    def percent_to_scale(self, percent: int) -> float:
        """缩放百分比转换到缩放比例。"""
        return percent / 100.0

    def clamp_scale(self, scale: float) -> float:
        """将缩放比例限制在允许范围内。"""
        return float(clamp(scale, MIN_SCALE, MAX_SCALE))

    def apply_scale(self, is_in: bool = True, scale: float = 1.1) -> None:
        """应用缩放比例。"""
        new_scale: float = self.scale * scale if is_in else self.scale / scale
        self.scale = self.clamp_scale(new_scale)

    def set_scale_from_percent(self, percent: int) -> None:
        """根据百分比缩放设置缩放比例。"""
        self.scale = self.percent_to_scale(percent)

    # endregion

    # region 坐标转换
    def point_to_relative(self, point: QtCore.QPoint) -> QtCore.QPoint:
        """点位转换到相对点位。"""
        return QtCore.QPoint(
            point.x() - self.relative_origin.x(),
            point.y() - self.relative_origin.y(),
        )

    def relative_to_point(self, relative_point: QtCore.QPoint) -> QtCore.QPoint:
        """相对点位转换到点位。"""
        return QtCore.QPoint(
            self.relative_origin.x() + relative_point.x(),
            self.relative_origin.y() + relative_point.y(),
        )

    def point_to_percent(self, point: QtCore.QPoint) -> QtCore.QPointF:
        """点位转换到百分比点位。"""
        return QtCore.QPointF(
            point.x() / self.image.width,
            1 - point.y() / self.image.height,
        )

    def percent_to_point(self, percent_point: QtCore.QPointF) -> QtCore.QPoint:
        """百分比点位转换到点位。"""
        return QtCore.QPoint(
            math.floor(percent_point.x() * self.image.width),
            math.floor((1 - percent_point.y()) * self.image.height),
        )

    # endregion
    def get_relative_origin(self) -> QtCore.QPoint:
        """获取相对原点位置。"""
        return self._relative_origin

    def set_relative_origin(self, position: QtCore.QPoint) -> None:
        """设置相对原点位置。"""
        self._relative_origin = position
        self.relative_x_range = (
            -self.relative_origin.x(),
            self.image.width - self.relative_origin.x(),
        )
        self.relative_y_range = (
            -self.relative_origin.y(),
            self.image.height - self.relative_origin.y(),
        )
        self.emit_changed()

    _relative_origin = QtCore.QPoint(0, 0)
    """相对原点位置实际值。"""
    relative_origin: QtCore.QPoint = property(get_relative_origin, set_relative_origin)
    """相对原点位置。"""
    # endregion

    # region 锚点
    def get_anchor(self) -> QtCore.QPoint:
        """获取锚点。"""
        return self.get_config().anchor

    def set_anchor(self, anchor: QtCore.QPoint) -> None:
        """设置锚点。"""
        anchor = self.clamp_point_to_maximum(anchor)
        self.get_config().anchor = anchor
        self.anchor_percent = self.point_to_percent(anchor)
        self.anchor_relative = self.point_to_relative(anchor)
        self.emit_changed()

    anchor: QtCore.QPoint = property(get_anchor, set_anchor)
    """锚点。"""

    def set_anchor_from_percent(self, percent_anchor: QtCore.QPointF) -> None:
        """根据百分比锚点设置锚点。"""
        self.anchor = self.percent_to_point(percent_anchor)

    def set_anchor_from_relative(self, relative_point: QtCore.QPoint) -> None:
        """根据相对锚点设置锚点。"""
        self.anchor = self.relative_to_point(relative_point)

    # endregion

    # region 矩形
    def get_rect_size_maximum(self, point: QtCore.QPoint) -> QtCore.QSize:
        """获取矩形在指定点位下的最大大小。"""
        return QtCore.QSize(
            clamp(point.x(), 0, self.image.width - point.x()),
            clamp(point.y(), 0, self.image.height - point.y()),
        )

    def get_rect(self) -> QtCore.QRect:
        """获取无单位矩形。"""
        return self.get_config().rect

    def set_rect(self, new_rect: QtCore.QRect) -> None:
        """设置矩形。"""
        rect: QtCore.QRect = self.get_config().rect

        position: QtCore.QPoint = self.clamp_point_to_maximum(new_rect.topLeft())
        rect.setTopLeft(position)

        self.rect_size_maximum = self.get_rect_size_maximum(position)
        rect.setWidth(
            clamp(new_rect.width(), 0, self.rect_size_maximum.width()),
        )
        rect.setHeight(
            clamp(new_rect.height(), 0, self.rect_size_maximum.height()),
        )
        self.rect_relative = QtCore.QRect(self.point_to_relative(position), rect.size())
        self.emit_changed()

    rect: QtCore.QRect = property(get_rect, set_rect)
    """无单位矩形。"""

    def set_rect_from_corners(
        self, corner1: QtCore.QPoint, corner2: QtCore.QPoint
    ) -> None:
        """根据两个对角点设置矩形（顺序无关）。"""
        self.rect = QtCore.QRect(corner1, corner2).normalized()

    def rect_alignment_to_edges(self) -> None:
        """对齐矩形到图像非透明区域的包围盒。"""
        left, top, right, bottom = self.image.getbbox() or (0, 0, 0, 0)
        self.rect = QtCore.QRect(left, top, right - left, bottom - top)

    def set_rect_from_relative(self, relative_rect: QtCore.QRect) -> None:
        """根据相对矩形设置矩形。"""
        position: QtCore.QPoint = self.relative_to_point(relative_rect.topLeft())
        self.rect = QtCore.QRect(position, relative_rect.size())

    def get_preview_rect(self) -> QtCore.QRect:
        """获取预览矩形。"""
        return self._preview_rect

    def set_preview_rect(self, new_preview_rect: QtCore.QRect) -> None:
        """设置预览矩形。"""
        preview_rect: QtCore.QRect = self._preview_rect
        position: QtCore.QPoint = self.clamp_point_to_maximum(
            new_preview_rect.topLeft()
        )
        preview_rect.setTopLeft(position)

        size_maximum: QtCore.QSize = self.get_rect_size_maximum(position)
        preview_rect.setWidth(clamp(new_preview_rect.width(), 0, size_maximum.width()))
        preview_rect.setHeight(
            clamp(new_preview_rect.height(), 0, size_maximum.height()),
        )
        self.emit_changed()

    _preview_rect = QtCore.QRect(0, 0, 0, 0)
    """预览有单位矩形实际值。"""
    preview_rect: QtCore.QRect = property(get_preview_rect, set_preview_rect)
    """预览矩形。"""

    def set_preview_rect_from_corner(self, corner: QtCore.QPoint) -> None:
        """由点和预览矩形位置设置预览矩形。"""
        position: QtCore.QPoint = self.preview_rect.topLeft()
        size: QtCore.QSize = corner - position
        self.preview_rect = QtCore.QRect(position, size)

    # endregion
