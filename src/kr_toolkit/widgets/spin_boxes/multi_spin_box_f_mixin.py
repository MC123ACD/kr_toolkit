import sys
from typing import ClassVar, cast

from PySide6 import QtCore, QtWidgets

from .base_multi_spin_box import BaseMultiSpinBox
from .spin_box_f import SpinBoxF


class MultiSpinBoxFMixin[ValueT]:
    """多旋钮浮点组件，只能和 `BaseMultiSpinBox` 组合使用。"""

    SPIN_BOX_CLASS: ClassVar = SpinBoxF
    """旋钮类。"""

    _decimals: int
    """小数位数。"""

    def __init__(
        self,
        parent: QtWidgets.QWidget | None = None,
        text: str = "",
        suffix: str = "",
        single_step: float = 1.0,
        minimum: float = 0.0,
        maximum: float = sys.float_info.max,
        value: ValueT = None,
        decimals: int = 2,
    ) -> None:
        super().__init__(
            parent,
            text,
            suffix,
            single_step,
            minimum,
            maximum,
            value,
        )
        self.set_decimals(decimals)

    def get_decimals(self) -> int:
        """获取小数位数。"""
        return self._decimals

    def set_decimals(self, decimals: int) -> None:
        """设置小数位数。"""
        self._decimals = decimals
        for spin_box in self.get_spin_boxes():
            spin_box.set_decimals(decimals)

    def get_spin_boxes(self) -> list[SpinBoxF]:
        """获取所有旋钮。"""
        return self.super().get_spin_boxes()

    def super(self) -> BaseMultiSpinBox[float, ValueT, SpinBoxF]:
        """获取父类实例。"""
        return cast(BaseMultiSpinBox[float, ValueT, SpinBoxF], super())
