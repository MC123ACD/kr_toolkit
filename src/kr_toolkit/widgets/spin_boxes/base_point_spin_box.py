from typing import ClassVar

from PySide6 import QtCore

from .base_multi_spin_box import BaseMultiSpinBox
from .spin_box import SpinBox
from .spin_box_f import SpinBoxF


class BasePointSpinBox[
    NumberT: int | float,
    PointT: QtCore.QPoint | QtCore.QPointF,
    SpinBoxT: SpinBox | SpinBoxF,
](BaseMultiSpinBox[NumberT, PointT, SpinBoxT]):
    """点旋钮基类。"""

    value_changed = QtCore.Signal(QtCore.QPoint)
    """点值改变时发出。

    Args:
        1 (QtCore.QPoint): 改变后的点值。
    """

    DEFAULT_VALUE: ClassVar = QtCore.QPoint(0, 0)

    _x_spin_box: SpinBoxT
    """X 坐标旋钮。"""
    _y_spin_box: SpinBoxT
    """Y 坐标旋钮。"""

    def on_init_spin_boxes(self) -> None:
        self._x_spin_box = self.SPIN_BOX_CLASS(prefix="x")
        self._x_spin_box.value_changed.connect(self._on_x_spin_box_value_changed)
        self.register_spin_box(self._x_spin_box)

        self._y_spin_box = self.SPIN_BOX_CLASS(prefix="y")
        self._y_spin_box.value_changed.connect(self._on_y_spin_box_value_changed)
        self.register_spin_box(self._y_spin_box)

    def on_set_value(self, value: PointT) -> None:
        with QtCore.QSignalBlocker(self.get_x_spin_box()):
            self.set_x(value.x())
        with QtCore.QSignalBlocker(self.get_y_spin_box()):
            self.set_y(value.y())

    # region X 坐标相关方法
    def get_x_spin_box(self) -> SpinBoxT:
        """获取 X 坐标旋钮。"""
        return self._x_spin_box

    def get_x(self) -> NumberT:
        """获取 X 坐标。"""
        return self.get_x_spin_box().get_value()

    def set_x(self, x: NumberT) -> None:
        """设置 X 坐标。"""
        self._value.setX(x)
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
        return self._y_spin_box

    def get_y(self) -> NumberT:
        """获取 Y 坐标。"""
        return self.get_y_spin_box().get_value()

    def set_y(self, y: NumberT) -> None:
        """设置 Y 坐标。"""
        self._value.setY(y)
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

    def set_value_from_xy(self, x: NumberT, y: NumberT) -> None:
        """根据分量设置点值。"""
        self.set_value(QtCore.QPoint(x, y))

    def _on_x_spin_box_value_changed(self, x: NumberT) -> None:
        """X 坐标旋钮值改变时调用。"""
        self._value.setX(x)

    def _on_y_spin_box_value_changed(self, y: NumberT) -> None:
        """Y 坐标旋钮值改变时调用。"""
        self._value.setY(y)
