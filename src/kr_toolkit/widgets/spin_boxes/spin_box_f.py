import sys
from typing import ClassVar

from PySide6 import QtCore, QtWidgets

from .base_spin_box import BaseSpinBox


class SpinBoxF(BaseSpinBox[float, QtWidgets.QDoubleSpinBox]):
    """浮点旋钮控件。"""

    value_changed = QtCore.Signal(float)
    """值改变时发出。

    Args:
        1 (float): 改变后的值。
    """

    _QSPIN_BOX_CLASS: ClassVar = QtWidgets.QDoubleSpinBox

    def __init__(
        self,
        parent: QtWidgets.QWidget | None = None,
        prefix: str = "",
        suffix: str = "",
        single_step: float = 1.0,
        minimum: float = 0.0,
        maximum: float = sys.float_info.max,
        value: float = 0.0,
        decimals: int = 2,
    ) -> None:
        super().__init__(
            parent,
            prefix,
            suffix,
            minimum,
            maximum,
            single_step,
            value,
        )
        self.set_decimals(decimals)

    def get_decimals(self) -> int:
        """获取小数位数。"""
        return self.get_qspin_box().decimals()

    def set_decimals(self, decimals: int) -> None:
        """设置小数位数。"""
        self.get_qspin_box().setDecimals(decimals)
