from typing import ClassVar

from PySide6 import QtCore

from .base_multi_spin_box import BaseMultiSpinBox
from .spin_box import SpinBox
from .spin_box_f import SpinBoxF


class BaseSizeSpinBox[
    NumberT: int | float,
    SizeT: QtCore.QSize | QtCore.QSizeF,
    SpinBoxT: SpinBox | SpinBoxF,
](BaseMultiSpinBox[NumberT, SizeT, SpinBoxT]):
    """大小旋钮基类。"""

    value_changed = QtCore.Signal(QtCore.QSize)
    """大小值改变时发出。

    Args:
        1 (QtCore.QSize): 改变后的大小值。
    """

    DEFAULT_VALUE: ClassVar = QtCore.QSize(0, 0)

    _w_spin_box: SpinBoxT
    """宽度旋钮。"""
    _h_spin_box: SpinBoxT
    """高度旋钮。"""

    def on_init_spin_boxes(self) -> None:
        self._w_spin_box = self.SPIN_BOX_CLASS(prefix="w")
        self._w_spin_box.value_changed.connect(self._on_w_spin_box_value_changed)
        self.register_spin_box(self._w_spin_box)

        self._h_spin_box = self.SPIN_BOX_CLASS(prefix="h")
        self._h_spin_box.value_changed.connect(self._on_h_spin_box_value_changed)
        self.register_spin_box(self._h_spin_box)

    def on_set_value(self, value: SizeT) -> None:
        with QtCore.QSignalBlocker(self.get_w_spin_box()):
            self.set_w(value.width())
        with QtCore.QSignalBlocker(self.get_h_spin_box()):
            self.set_h(value.height())

    # region 宽度相关方法
    def get_w_spin_box(self) -> SpinBoxT:
        """获取宽度旋钮。"""
        return self._w_spin_box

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
        return self._h_spin_box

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

    def set_value_from_wh(self, w: NumberT, h: NumberT) -> None:
        """根据分量设置大小值。"""
        self.set_value(QtCore.QSize(w, h))

    def _on_w_spin_box_value_changed(self, w: NumberT) -> None:
        """宽度旋钮值改变时调用。"""
        self._value.setWidth(w)

    def _on_h_spin_box_value_changed(self, h: NumberT) -> None:
        """高度旋钮值改变时调用。"""
        self._value.setHeight(h)
