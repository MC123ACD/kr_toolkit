from PySide6 import QtCore

from .base_point_spin_box import BasePointSpinBox
from .multi_spin_box_f_mixin import MultiSpinBoxFMixin
from .spin_box_f import SpinBoxF


class PointFSpinBox(
    MultiSpinBoxFMixin[QtCore.QPointF],
    BasePointSpinBox[float, QtCore.QPointF, SpinBoxF],
):
    """点旋钮，`float` 类型。"""

    value_changed = QtCore.Signal(QtCore.QPointF)
    """点值改变时发出。

    Args:
        1 (QtCore.QPointF): 改变后的点值。
    """
