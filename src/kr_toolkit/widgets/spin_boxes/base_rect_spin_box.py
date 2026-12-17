from typing import ClassVar

from PySide6 import QtCore

from .base_multi_spin_box import BaseMultiSpinBox
from .point_f_spin_box import PointFSpinBox
from .point_spin_box import PointSpinBox
from .size_f_spin_box import SizeFSpinBox
from .size_spin_box import SizeSpinBox
from .spin_box import SpinBox
from .spin_box_f import SpinBoxF


class BaseRectSpinBox[
    NumberT: int | float,
    RectT: QtCore.QRect | QtCore.QRectF,
    SpinBoxT: SpinBox | SpinBoxF,
    PointT: QtCore.QPoint | QtCore.QPointF,
    PointSpinBoxT: PointSpinBox | PointFSpinBox,
    SizeT: QtCore.QSize | QtCore.QSizeF,
    SizeSpinBoxT: SizeSpinBox | SizeFSpinBox,
](BaseMultiSpinBox[NumberT, RectT, SpinBoxT]):
    """矩形旋钮基类。"""

    value_changed = QtCore.Signal(QtCore.QRect)
    """矩形值改变时发出。

    Args:
        1 (QtCore.QRect): 改变后的矩形值。
    """

    DEFAULT_VALUE: ClassVar = QtCore.QRect(0, 0, 0, 0)
    POSITION_SPIN_BOX_CLASS: ClassVar[PointSpinBoxT] = PointSpinBox
    """位置旋钮类。"""
    SIZE_SPIN_BOX_CLASS: ClassVar[SizeSpinBoxT] = SizeSpinBox
    """大小旋钮类。"""

    _position_spin_box: PointSpinBoxT
    """位置旋钮。"""
    _size_spin_box: SizeSpinBoxT
    """大小旋钮。"""

    def on_init_spin_boxes(self) -> None:
        self._position_spin_box = self.POSITION_SPIN_BOX_CLASS()
        self._position_spin_box.value_changed.connect(
            self._on_position_spin_box_value_changed
        )
        self.register_spin_box(self._position_spin_box)

        self._size_spin_box = self.SIZE_SPIN_BOX_CLASS()
        self._size_spin_box.value_changed.connect(self._on_size_spin_box_value_changed)
        self.register_spin_box(self._size_spin_box)

    def on_set_value(self, value: RectT) -> None:
        with QtCore.QSignalBlocker(self.get_position_spin_box()):
            self.set_position(value.topLeft())
        with QtCore.QSignalBlocker(self.get_size_spin_box()):
            self.set_size(value.size())

    # region X 坐标相关方法
    def get_x_spin_box(self) -> SpinBoxT:
        """获取 X 坐标旋钮。"""
        return self.get_position_spin_box().get_x_spin_box()

    def get_x(self) -> NumberT:
        """获取 X 坐标。"""
        return self.get_x_spin_box().get_value()

    def set_x(self, x: NumberT) -> None:
        """设置 X 坐标。"""
        self.get_x_spin_box().set_value(x)

    def get_x_minimum(self) -> NumberT:
        """获取 X 坐标最小值。"""
        return self.get_x_spin_box().get_minimum()

    def set_x_minimum(self, minimum: NumberT) -> None:
        """设置 X 坐标最小值。"""
        self.get_x_spin_box().set_minimum(minimum)

    def get_x_maximum(self) -> NumberT:
        """获取 X 坐标最大值。"""
        return self.get_x_spin_box().get_maximum()

    def set_x_maximum(self, maximum: NumberT) -> None:
        """设置 X 坐标最大值。"""
        self.get_x_spin_box().set_maximum(maximum)

    def set_x_range(self, minimum: NumberT, maximum: NumberT) -> None:
        """设置 X 坐标范围。"""
        self.get_x_spin_box().set_range(minimum, maximum)

    def set_x_range_from_tuple(self, range: tuple[NumberT, NumberT]) -> None:
        """根据元组设置 X 坐标范围。"""
        self.get_x_spin_box().set_range_from_tuple(*range)

    # endregion

    # region Y 坐标相关方法
    def get_y_spin_box(self) -> SpinBoxT:
        """获取 Y 坐标旋钮。"""
        return self.get_position_spin_box().get_y_spin_box()

    def get_y(self) -> NumberT:
        """获取 Y 坐标。"""
        return self.get_y_spin_box().get_value()

    def set_y(self, y: NumberT) -> None:
        """设置 Y 坐标。"""
        self.get_y_spin_box().set_value(y)

    def get_y_minimum(self) -> NumberT:
        """获取 Y 坐标最小值。"""
        return self.get_y_spin_box().get_minimum()

    def set_y_minimum(self, minimum: NumberT) -> None:
        """设置 Y 坐标最小值。"""
        self.get_y_spin_box().set_minimum(minimum)

    def get_y_maximum(self) -> NumberT:
        """获取 Y 坐标最大值。"""
        return self.get_y_spin_box().get_maximum()

    def set_y_maximum(self, maximum: NumberT) -> None:
        """设置 Y 坐标最大值。"""
        self.get_y_spin_box().set_maximum(maximum)

    def set_y_range(self, minimum: NumberT, maximum: NumberT) -> None:
        """设置 Y 坐标范围。"""
        self.get_y_spin_box().set_range(minimum, maximum)

    def set_y_range_from_tuple(self, range: tuple[NumberT, NumberT]) -> None:
        """根据元组设置 Y 坐标范围。"""
        self.get_y_spin_box().set_range_from_tuple(*range)

    # endregion

    # region 位置相关方法
    def get_position_spin_box(self) -> PointSpinBoxT:
        """获取位置旋钮。"""
        return self._position_spin_box

    def get_position(self) -> PointT:
        """获取矩形位置。"""
        return self.get_position_spin_box().get_value()

    def set_position(self, position: PointT) -> None:
        """设置矩形位置。"""
        self.get_position_spin_box().set_value(position)

    def set_position_from_xy(self, x: NumberT, y: NumberT) -> None:
        """根据分量设置矩形位置。"""
        self.get_position_spin_box().set_value(QtCore.QPoint(x, y))

    # endregion

    # region 宽度相关方法
    def get_w_spin_box(self) -> SpinBoxT:
        """获取宽度旋钮。"""
        return self.get_size_spin_box().get_w_spin_box()

    def get_w(self) -> NumberT:
        """获取宽度。"""
        return self.get_w_spin_box().get_value()

    def set_w(self, w: NumberT) -> None:
        """设置宽度。"""
        self.get_w_spin_box().set_value(w)

    def get_w_minimum(self) -> NumberT:
        """获取宽度最小值。"""
        return self.get_w_spin_box().get_minimum()

    def set_w_minimum(self, minimum: NumberT) -> None:
        """设置宽度最小值。"""
        self.get_w_spin_box().set_minimum(minimum)

    def get_w_maximum(self) -> NumberT:
        """获取宽度最大值。"""
        return self.get_w_spin_box().get_maximum()

    def set_w_maximum(self, maximum: NumberT) -> None:
        """设置宽度最大值。"""
        self.get_w_spin_box().set_maximum(maximum)

    def set_w_range(self, minimum: NumberT, maximum: NumberT) -> None:
        """设置宽度范围。"""
        self.get_w_spin_box().set_range(minimum, maximum)

    def set_w_range_from_tuple(self, range: tuple[NumberT, NumberT]) -> None:
        """根据元组设置宽度范围。"""
        self.get_w_spin_box().set_range_from_tuple(*range)

    # endregion

    # region 高度相关方法
    def get_h_spin_box(self) -> SpinBoxT:
        """获取高度旋钮。"""
        return self.get_size_spin_box().get_h_spin_box()

    def get_h(self) -> NumberT:
        """获取高度。"""
        return self.get_h_spin_box().get_value()

    def set_h(self, h: NumberT) -> None:
        """设置高度。"""
        self.get_h_spin_box().set_value(h)

    def get_h_minimum(self) -> NumberT:
        """获取高度最小值。"""
        return self.get_h_spin_box().get_minimum()

    def set_h_minimum(self, minimum: NumberT) -> None:
        """设置高度最小值。"""
        self.get_h_spin_box().set_minimum(minimum)

    def get_h_maximum(self) -> NumberT:
        """获取高度最大值。"""
        return self.get_h_spin_box().get_maximum()

    def set_h_maximum(self, maximum: NumberT) -> None:
        """设置高度最大值。"""
        self.get_h_spin_box().set_maximum(maximum)

    def set_h_range(self, minimum: NumberT, maximum: NumberT) -> None:
        """设置高度范围。"""
        self.get_h_spin_box().set_range(minimum, maximum)

    def set_h_range_from_tuple(self, range: tuple[NumberT, NumberT]) -> None:
        """根据元组设置高度范围。"""
        self.get_h_spin_box().set_range_from_tuple(*range)

    # endregion

    # region 大小相关方法

    def get_size_spin_box(self) -> SizeSpinBoxT:
        """获取大小旋钮。"""
        return self._size_spin_box

    def get_size(self) -> SizeT:
        """获取矩形大小。"""
        return self.get_size_spin_box().get_value()

    def set_size(self, size: SizeT) -> None:
        """设置矩形大小。"""
        self.get_size_spin_box().set_value(size)

    def set_size_from_wh(self, w: NumberT, h: NumberT) -> None:
        """根据分量设置矩形大小。"""
        self.get_size_spin_box().set_value(QtCore.QSize(w, h))

    # endregion

    def set_value_from_xywh(
        self, x: NumberT, y: NumberT, w: NumberT, h: NumberT
    ) -> None:
        """根据分量设置矩形值。"""
        self.set_value(QtCore.QRect(x, y, w, h))

    def set_value_from_position_size(self, position: PointT, size: SizeT) -> None:
        """根据位置和大小设置矩形值。"""
        self.set_value(QtCore.QRect(position, size))

    def _on_position_spin_box_value_changed(self, position: PointT) -> None:
        """位置旋钮值改变时调用。"""
        self._value.setTopLeft(position)

    def _on_size_spin_box_value_changed(self, size: SizeT) -> None:
        """大小旋钮值改变时调用。"""
        self._value.setSize(size)
        self.value_changed.emit(self._value)
