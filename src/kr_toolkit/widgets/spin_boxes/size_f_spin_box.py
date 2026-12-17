from PySide6 import QtCore

from .base_size_spin_box import BaseSizeSpinBox
from .multi_spin_box_f_mixin import MultiSpinBoxFMixin
from .spin_box_f import SpinBoxF


class SizeFSpinBox(
    MultiSpinBoxFMixin[QtCore.QSizeF], BaseSizeSpinBox[float, QtCore.QSizeF, SpinBoxF]
):
    """大小旋钮，`float` 类型。"""

    value_changed = QtCore.Signal(QtCore.QSizeF)
    """大小值改变时发出。

    Args:
        1 (QtCore.QSizeF): 改变后的大小值。
    """
